import axiosInstance from '@/api/axios';

// Centralized service for AI tutor chat API calls

export const chatService = {
  // GET /student/chat/sessions — list all chat sessions
  getSessions: () =>
    axiosInstance.get('/api/v1/student/chat/sessions'),

  // GET /student/chat/sessions/:sessionId — get session with messages 
  getSessionDetail: (sessionId: string) =>
    axiosInstance.get(`/api/v1/student/chat/sessions/${sessionId}`),

  // POST /student/courses/:courseId/chat — send message (creates or continues session) 
  sendMessage: (courseId: string, message: string, sessionId?: string) =>
    axiosInstance.post(`/api/v1/student/courses/${courseId}/chat`, {
      message,
      ...(sessionId ? { session_id: sessionId } : {}),
    }),

  // DELETE /student/chat/:sessionId — delete a session 
  deleteSession: (sessionId: string) =>
    axiosInstance.delete(`/api/v1/student/chat/${sessionId}`),
};
