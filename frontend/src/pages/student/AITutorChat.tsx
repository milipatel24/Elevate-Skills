import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { chatService } from '@/services/chatService';
import {
  ArrowLeft, Send, MessageSquare, Plus, Trash2, Bot, User,
  Loader2, AlertTriangle
} from 'lucide-react';

interface ChatSession {
  session_id: string;
  user_id: string;
  course_id: string;
  title: string | null;
  created_at: string;
  updated_at: string | null;
}

interface ChatMessage {
  message_id: string;
  session_id: string;
  sender_type: string;
  message_text: string;
  created_at: string;
}

const AITutorChat: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();

  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(true);
  const [messagesLoading, setMessagesLoading] = useState(false);
  const [error, setError] = useState('');

  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [deleting, setDeleting] = useState<string | null>(null);

  const chatContainerRef = useRef<HTMLDivElement>(null);

  // Fetch all sessions
  useEffect(() => {
    const fetchSessions = async () => {
      try {
        setLoading(true);
        setError('');
        const res = await chatService.getSessions();
        const data = res.data.data || res.data;
        // Filter sessions for current course
        const courseSessions = (data.items || data || []).filter(
          (s: ChatSession) => s.course_id === courseId
        );
        setSessions(courseSessions);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load chat sessions.');
      } finally {
        setLoading(false);
      }
    };

    if (courseId) fetchSessions();
  }, [courseId]);

  // Fetch messages when active session changes
  useEffect(() => {
    if (!activeSessionId) {
      setMessages([]);
      return;
    }

    const fetchMessages = async () => {
      try {
        setMessagesLoading(true);
        const res = await chatService.getSessionDetail(activeSessionId);
        const data = res.data.data || res.data;
        setMessages(data.messages || []);
      } catch {
        setMessages([]);
      } finally {
        setMessagesLoading(false);
      }
    };

    fetchMessages();
  }, [activeSessionId]);

  // Auto-scroll to bottom
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
    }
  }, [messages, sending]);

  const handleSend = async () => {
    if (!input.trim() || !courseId || sending) return;

    const userMessage = input.trim();
    setInput('');
    setSending(true);

    // Optimistically add user message
    const tempUserMsg: ChatMessage = {
      message_id: `temp-${Date.now()}`,
      session_id: activeSessionId || '',
      sender_type: 'user',
      message_text: userMessage,
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, tempUserMsg]);

    try {
      const res = await chatService.sendMessage(courseId, userMessage, activeSessionId || undefined);
      const data = res.data.data || res.data;

      // If this was a new session, update the session ID and refresh sessions list
      if (!activeSessionId && data.session_id) {
        setActiveSessionId(data.session_id);
        // Refresh sessions
        const sessRes = await chatService.getSessions();
        const sessData = sessRes.data.data || sessRes.data;
        setSessions((sessData.items || sessData || []).filter(
          (s: ChatSession) => s.course_id === courseId
        ));
      }

      // Add assistant response
      const assistantMsg: ChatMessage = {
        message_id: `assistant-${Date.now()}`,
        session_id: data.session_id,
        sender_type: 'assistant',
        message_text: data.assistant_message,
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, assistantMsg]);
    } catch (err: any) {
      // Remove optimistic user message on error
      setMessages(prev => prev.filter(m => m.message_id !== tempUserMsg.message_id));
      setError(err.response?.data?.detail || 'Failed to send message. Please try again.');
      setInput(userMessage);
    } finally {
      setSending(false);
    }
  };

  const handleNewChat = () => {
    setActiveSessionId(null);
    setMessages([]);
  };

  const handleDeleteSession = async (sessionId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Delete this chat session?')) return;

    try {
      setDeleting(sessionId);
      await chatService.deleteSession(sessionId);
      setSessions(prev => prev.filter(s => s.session_id !== sessionId));
      if (activeSessionId === sessionId) {
        setActiveSessionId(null);
        setMessages([]);
      }
    } catch {
      // Silently fail
    } finally {
      setDeleting(null);
    }
  };

  const formatTime = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  return (
    <>
      <div className="max-w-[1200px] mx-auto pb-4">
        {/* Header */}
        <div className="mb-4">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-1 text-base text-slate-500 hover:text-slate-800 transition mb-3"
          >
            <ArrowLeft className="h-4 w-4" /> Back
          </button>
          <h1 className="text-2xl font-bold text-slate-900">AI Tutor</h1>
          <p className="text-base text-slate-500">Ask questions about your course material</p>
        </div>

        {error && (
          <div className="mb-4 rounded-lg bg-red-50 border border-red-200 p-3 text-sm text-red-600 flex items-start gap-2">
            <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
            {error}
            <button onClick={() => setError('')} className="ml-auto text-red-400 hover:text-red-600">×</button>
          </div>
        )}

        <div className="flex gap-4 h-[calc(100vh-250px)] min-h-[500px]">
          {/* Sessions Sidebar */}
          <aside className="w-72 shrink-0 border border-slate-200 rounded-xl bg-white shadow-sm overflow-hidden flex flex-col hidden md:flex">
            <div className="p-3 border-b border-slate-100">
              <button
                onClick={handleNewChat}
                className="w-full flex items-center justify-center gap-2 py-2.5 rounded-lg bg-blue-600 text-white text-base font-semibold hover:bg-blue-700 transition"
              >
                <Plus className="h-4 w-4" /> New Chat
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-2 space-y-1">
              {loading ? (
                <div className="p-4 text-center">
                  <Loader2 className="h-5 w-5 animate-spin mx-auto text-slate-400" />
                </div>
              ) : sessions.length === 0 ? (
                <div className="p-6 text-center text-slate-400 text-sm">
                  <MessageSquare className="h-8 w-8 mx-auto mb-2 text-slate-300" />
                  No chat sessions yet
                </div>
              ) : (
                sessions.map((session) => (
                  <button
                    key={session.session_id}
                    onClick={() => setActiveSessionId(session.session_id)}
                    className={`w-full flex items-center justify-between p-3 rounded-lg text-left transition group ${activeSessionId === session.session_id
                        ? 'bg-blue-50'
                        : 'hover:bg-slate-50'
                      }`}
                  >
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-bold text-slate-900 truncate">
                        {session.title || 'Chat Session'}
                      </p>
                      <p className="text-xs text-slate-500 mt-0.5">
                        {formatDate(session.created_at)}
                      </p>
                    </div>
                    <button
                      onClick={(e) => handleDeleteSession(session.session_id, e)}
                      className="opacity-0 group-hover:opacity-100 text-slate-400 hover:text-red-500 transition p-1"
                      disabled={deleting === session.session_id}
                    >
                      {deleting === session.session_id ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <Trash2 className="h-3.5 w-3.5" />
                      )}
                    </button>
                  </button>
                ))
              )}
            </div>
          </aside>

          {/* Chat Area */}
          <div className="flex-1 border border-slate-200 rounded-xl bg-white shadow-sm overflow-hidden flex flex-col">
            {/* Messages */}
            <div ref={chatContainerRef} className="flex-1 overflow-y-auto p-4 space-y-4">
              {messagesLoading ? (
                <div className="flex items-center justify-center h-full">
                  <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
                </div>
              ) : messages.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-center">
                  <Bot className="h-14 w-14 text-blue-200 mb-4" />
                  <h3 className="text-xl font-bold text-slate-900 mb-1">AI Tutor</h3>
                  <p className="text-base text-slate-500 max-w-sm">
                    Ask any question about your course material and I'll help you understand it better.
                  </p>
                </div>
              ) : (
                messages.map((msg) => (
                  <div
                    key={msg.message_id}
                    className={`flex gap-3 ${msg.sender_type === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    {msg.sender_type !== 'user' && (
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-blue-100 text-blue-600">
                        <Bot className="h-4 w-4" />
                      </div>
                    )}
                    <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-base ${msg.sender_type === 'user'
                        ? 'bg-blue-600 text-white rounded-br-sm'
                        : 'bg-slate-100 text-slate-800 rounded-bl-sm'
                      }`}>
                      <p className="whitespace-pre-wrap">{msg.message_text}</p>
                      <p className={`text-xs mt-1 ${msg.sender_type === 'user' ? 'text-blue-200' : 'text-slate-400'
                        }`}>
                        {formatTime(msg.created_at)}
                      </p>
                    </div>
                    {msg.sender_type === 'user' && (
                      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-600">
                        <User className="h-4 w-4" />
                      </div>
                    )}
                  </div>
                ))
              )}

              {sending && (
                <div className="flex gap-3">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-blue-100 text-blue-600">
                    <Bot className="h-4 w-4" />
                  </div>
                  <div className="bg-slate-100 rounded-2xl rounded-bl-sm px-4 py-3">
                    <div className="flex items-center gap-1">
                      <span className="h-2 w-2 rounded-full bg-slate-400 animate-bounce" style={{ animationDelay: '0ms' }} />
                      <span className="h-2 w-2 rounded-full bg-slate-400 animate-bounce" style={{ animationDelay: '150ms' }} />
                      <span className="h-2 w-2 rounded-full bg-slate-400 animate-bounce" style={{ animationDelay: '300ms' }} />
                    </div>
                  </div>
                </div>
              )}


            </div>

            {/* Input */}
            <div className="border-t border-slate-100 p-4">
              <form
                onSubmit={(e) => { e.preventDefault(); handleSend(); }}
                className="flex items-end gap-3"
              >
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder="Ask a question about the course..."
                  rows={1}
                  className="flex-1 resize-none rounded-xl border border-slate-300 px-4 py-3 text-base focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 max-h-32"
                />
                <button
                  type="submit"
                  disabled={!input.trim() || sending}
                  className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-600 text-white hover:bg-blue-700 transition disabled:opacity-50 shrink-0"
                >
                  {sending ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4" />
                  )}
                </button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default AITutorChat;
