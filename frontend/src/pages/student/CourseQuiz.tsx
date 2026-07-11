import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { quizService } from '@/services/quizService';
import {
  ArrowLeft, HelpCircle, XCircle, Clock,
  Trophy, AlertTriangle, Loader2, ChevronRight, Star, CheckCircle,
  ClipboardList, BadgeCheck, Info, FileText, History, ArrowRight, Lock,
  BarChart, X, RotateCcw, List
} from 'lucide-react';

interface Question {
  question_id: string;
  question_text: string;
  marks: number;
  sort_order: number;
}

interface Quiz {
  quiz_id: string;
  title: string;
  description: string | null;
  total_marks: number;
  passing_marks: number;
  time_limit_minutes: number | null;
  questions: Question[];
}

interface AttemptStart {
  attempt_id: string;
  quiz_id: string;
  started_at: string | null;
  time_limit_minutes: number | null;
}

interface AnswerResult {
  question_id: string;
  question_text: string;
  given_answer: boolean;
  correct_answer: boolean;
  is_correct: boolean;
  marks_obtained: number;
}

interface AttemptResult {
  attempt_id: string;
  score: number;
  total_marks: number;
  passing_marks: number;
  result_status: string;
  answers: AnswerResult[];
}

interface AttemptListItem {
  attempt_id: string;
  started_at: string | null;
  submitted_at: string | null;
  score: number | null;
  result_status: string | null;
  is_best_attempt: boolean;
}

type View = 'overview' | 'attempt' | 'result' | 'history';

const CourseQuiz: React.FC = () => {
  const { enrollmentId } = useParams<{ enrollmentId: string }>();
  const navigate = useNavigate();

  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [view, setView] = useState<View>('overview');

  // Attempt state
  const [currentAttempt, setCurrentAttempt] = useState<AttemptStart | null>(null);
  const [answers, setAnswers] = useState<Record<string, boolean | null>>({});
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');

  // Result state
  const [result, setResult] = useState<AttemptResult | null>(null);

  // History state
  const [attempts, setAttempts] = useState<AttemptListItem[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);

  // Timer state
  const [timeRemaining, setTimeRemaining] = useState<number | null>(null);

  useEffect(() => {
    if (view === 'attempt' && currentAttempt?.time_limit_minutes) {
      let initialSeconds = currentAttempt.time_limit_minutes * 60;
      if (currentAttempt.started_at) {
        const start = new Date(currentAttempt.started_at).getTime();
        const now = Date.now();
        const elapsed = Math.floor((now - start) / 1000);
        initialSeconds = Math.max(0, initialSeconds - elapsed);
      }
      setTimeRemaining(initialSeconds);
    } else {
      setTimeRemaining(null);
    }
  }, [view, currentAttempt]);

  useEffect(() => {
    if (timeRemaining === null || timeRemaining <= 0 || view !== 'attempt' || submitting) return;

    const timerId = setTimeout(() => {
      setTimeRemaining(prev => (prev !== null ? prev - 1 : 0));
    }, 1000);

    return () => clearTimeout(timerId);
  }, [timeRemaining, view, submitting]);

  useEffect(() => {
    const fetchQuiz = async () => {
      try {
        setLoading(true);
        setError('');
        const res = await quizService.getQuiz(enrollmentId!);
        const data = res.data.data || res.data;
        setQuiz(data);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'No quiz available for this course.');
      } finally {
        setLoading(false);
      }
    };

    if (enrollmentId) fetchQuiz();
  }, [enrollmentId]);

  const handleStartAttempt = async () => {
    if (!enrollmentId) return;
    try {
      setSubmitError('');
      const res = await quizService.startAttempt(enrollmentId);
      const data = res.data.data || res.data;
      setCurrentAttempt(data);

      // Initialize answers
      const initial: Record<string, boolean | null> = {};
      quiz?.questions.forEach(q => { initial[q.question_id] = null; });
      setAnswers(initial);

      setView('attempt');
    } catch (err: any) {
      setSubmitError(err.response?.data?.detail || 'Failed to start quiz attempt.');
    }
  };

  const handleSubmit = async () => {
    if (!enrollmentId || !currentAttempt) return;

    // Validate all questions answered
    const unanswered = quiz?.questions.filter(q => answers[q.question_id] === null);
    if (unanswered && unanswered.length > 0) {
      setSubmitError(`Please answer all questions. ${unanswered.length} remaining.`);
      return;
    }

    const formattedAnswers = Object.entries(answers)
      .filter(([, v]) => v !== null)
      .map(([question_id, given_answer]) => ({
        question_id,
        given_answer: given_answer as boolean,
      }));

    try {
      setSubmitting(true);
      setSubmitError('');
      const res = await quizService.submitAttempt(enrollmentId, currentAttempt.attempt_id, formattedAnswers);
      const data = res.data.data || res.data;
      setResult(data);
      setView('result');
    } catch (err: any) {
      setSubmitError(err.response?.data?.detail || 'Failed to submit quiz. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleViewHistory = async () => {
    if (!enrollmentId) return;
    try {
      setHistoryLoading(true);
      const res = await quizService.getAttempts(enrollmentId);
      setAttempts(res.data.data || []);
      setView('history');
    } catch (err: any) {
      setSubmitError(err.response?.data?.detail || 'Failed to load attempt history.');
    } finally {
      setHistoryLoading(false);
    }
  };

  const handleViewAttemptResult = async (attemptId: string) => {
    if (!enrollmentId) return;
    try {
      setLoading(true);
      const res = await quizService.getAttemptResult(enrollmentId, attemptId);
      const data = res.data.data || res.data;
      setResult(data);
      setView('result');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load attempt result.');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return '—';
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <>
        <div className="flex items-center justify-center h-96">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        </div>
      </>
    );
  }

  if (error || !quiz) {
    return (
      <>
        <div className="max-w-2xl mx-auto py-16 text-center">
          <HelpCircle className="h-16 w-16 text-slate-300 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-slate-900 mb-2">Quiz Not Available</h2>
          <p className="text-sm text-slate-500 mb-6">{error || 'No quiz has been created for this course yet.'}</p>
          <button
            onClick={() => navigate(`/student/courses/${enrollmentId}`)}
            className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition"
          >
            Back to Course
          </button>
        </div>
      </>
    );
  }

  return (
    <>
      <div className="mx-auto pb-10">
        {/* Header Navigation */}
        {view !== 'attempt' && (
          <div className="flex items-center justify-between mb-8">
            <button
              onClick={() => navigate(`/student/courses/${enrollmentId}`)}
              className="flex items-center gap-2 text-sm font-medium text-blue-600 hover:text-blue-700 transition"
            >
              <ArrowLeft className="h-4 w-4" /> Back to Course
            </button>
            {view !== 'history' && (
              <button
                onClick={handleViewHistory}
                disabled={historyLoading}
                className="text-sm font-bold text-blue-700 hover:text-blue-800 transition"
              >
                {historyLoading ? 'Loading...' : 'View History'}
              </button>
            )}
          </div>
        )}

        {/* Title Section */}
        {view !== 'attempt' && (
          <div className="mb-8">
            <span className="inline-block px-3 py-1 bg-[#eef2fa] text-[#4b6bbd] text-[10px] font-bold tracking-wider rounded-full uppercase mb-3">
              Assessment
            </span>
            <h1 className="text-2xl font-bold text-slate-700 mb-2">{quiz.title}</h1>
            {quiz.description && (
              <p className="text-sm text-slate-500">{quiz.description}</p>
            )}
          </div>
        )}

        {submitError && (
          <div className="mb-6 rounded-xl bg-red-50 border border-red-200 p-4 text-sm text-red-600 flex items-start gap-2">
            <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
            {submitError}
          </div>
        )}

        {/* OVERVIEW VIEW */}
        {view === 'overview' && (
          <div className="bg-white rounded-[24px] p-8 shadow-sm border border-slate-100">
            {/* Stats Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 mb-8">
              <div className="flex flex-col items-center justify-center p-8 rounded-[20px] bg-[#f4f6fb]">
                <ClipboardList className="h-7 w-7 text-blue-600 mb-4" />
                <p className="text-[11px] font-bold text-slate-400 tracking-[0.15em] uppercase mb-1">Total Marks</p>
                <p className="text-xl font-medium text-slate-700">{quiz.total_marks}</p>
              </div>
              <div className="flex flex-col items-center justify-center p-8 rounded-[20px] bg-[#f4f6fb]">
                <BadgeCheck className="h-7 w-7 text-blue-600 mb-4" />
                <p className="text-[11px] font-bold text-slate-400 tracking-[0.15em] uppercase mb-1">Passing Marks</p>
                <p className="text-xl font-medium text-slate-700">{quiz.passing_marks}</p>
              </div>
              <div className="flex flex-col items-center justify-center p-8 rounded-[20px] bg-[#f4f6fb]">
                <HelpCircle className="h-7 w-7 text-slate-500 mb-4" />
                <p className="text-[11px] font-bold text-slate-400 tracking-[0.15em] uppercase mb-1">Questions</p>
                <p className="text-xl font-medium text-slate-700">{quiz.questions.length}</p>
              </div>
            </div>

            {/* Instructions & Rules Container */}
            <div className="bg-[#f8f9fc] rounded-[20px] p-7 mb-8">
              <div className="flex items-center gap-2 mb-6">
                <Info className="h-5 w-5 text-blue-700" />
                <h3 className="font-bold text-slate-700 text-sm">Instructions & Rules</h3>
              </div>

              <div className="space-y-6">
                <div className="flex gap-4 items-start">
                  <div className="bg-white p-2 rounded-full shadow-sm mt-0.5 shrink-0">
                    <Clock className="h-4 w-4 text-blue-400" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-700 text-sm mb-1">Time Limit: {quiz.time_limit_minutes || 15} minutes</h4>
                    <p className="text-[13px] text-slate-500">The timer starts once you click the start button. It cannot be paused.</p>
                  </div>
                </div>

                <div className="flex gap-4 items-start">
                  <div className="bg-white p-2 rounded-full shadow-sm mt-0.5 shrink-0">
                    <FileText className="h-4 w-4 text-blue-400" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-700 text-sm mb-1">Format: True/False</h4>
                    <p className="text-[13px] text-slate-500">This quiz contains True/False questions. You need at least {quiz.passing_marks} marks to pass.</p>
                  </div>
                </div>

                <div className="flex gap-4 items-start">
                  <div className="bg-white p-2 rounded-full shadow-sm mt-0.5 shrink-0">
                    <History className="h-4 w-4 text-blue-400" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-700 text-sm mb-1">Attempt Policy</h4>
                    <p className="text-[13px] text-slate-500">Only your highest score will be recorded. You have multiple attempts remaining.</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Action Section */}
            <div className="flex flex-col items-center">
              <button
                onClick={handleStartAttempt}
                className="bg-[#1c55e9] hover:bg-blue-700 text-white font-medium py-3.5 px-6 rounded-xl transition flex items-center justify-center gap-2 w-64"
              >
                Start Quiz Attempt <ArrowRight className="h-4 w-4" />
              </button>
              <div className="flex items-center gap-1.5 mt-4 text-slate-400 text-xs">
                <Lock className="h-3 w-3" />
                <span>Secure assessment mode enabled</span>
              </div>
            </div>
          </div>
        )}

        {/* ATTEMPT VIEW */}
        {view === 'attempt' && currentAttempt && (
          <div className="space-y-4">
            {/* Timer Header */}
            {timeRemaining !== null && (
              <div className="bg-[#eef2fa] text-[#4b6bbd] font-semibold py-3 px-6 rounded-xl flex items-center justify-between mb-8">
                <div className="flex items-center gap-2">
                  <Clock className="h-5 w-5" />
                  <span>Time Remaining</span>
                </div>
                <span>{Math.floor(timeRemaining / 60)}:{(timeRemaining % 60).toString().padStart(2, '0')}</span>
              </div>
            )}

            {/* Header (Back to course, Title, View History) */}
            <div className="flex items-start justify-between mb-8">
              <div>
                <button
                  onClick={() => navigate(`/student/courses/${enrollmentId}`)}
                  className="flex items-center gap-2 text-sm font-medium text-blue-600 hover:text-blue-700 transition mb-3"
                >
                  <ArrowLeft className="h-4 w-4" /> Back to Course
                </button>
                <h1 className="text-3xl font-bold text-slate-800 mb-2">{quiz.title}</h1>
                {quiz.description && (
                  <p className="text-sm text-slate-500">{quiz.description}</p>
                )}
              </div>
              <button
                onClick={handleViewHistory}
                disabled={historyLoading}
                className="flex items-center gap-2 px-4 py-2 text-sm font-bold text-blue-700 bg-white border border-slate-200 rounded-xl hover:bg-slate-50 transition shadow-sm mt-1"
              >
                <History className="h-4 w-4" /> View History
              </button>
            </div>

            {quiz.questions
              .sort((a, b) => a.sort_order - b.sort_order)
              .map((q, idx) => (
                <div key={q.question_id} className="bg-white rounded-[20px] p-6 shadow-sm border border-slate-100 flex flex-col mb-4">
                  <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-4">
                      <span className="flex h-10 w-10 items-center justify-center rounded-full bg-[#1c55e9] text-sm font-bold text-white shrink-0 shadow-md">
                        {idx + 1}
                      </span>
                      <p className="text-[17px] font-bold text-slate-800">{q.question_text}</p>
                    </div>
                    <span className="bg-[#f0f3f8] text-[#718096] text-xs font-bold px-3 py-1.5 rounded-full whitespace-nowrap">
                      {q.marks} marks
                    </span>
                  </div>

                  <div className="flex gap-4">
                    <button
                      onClick={() => setAnswers(prev => ({ ...prev, [q.question_id]: true }))}
                      className={`flex-1 py-4 rounded-xl border-2 text-sm font-bold transition ${answers[q.question_id] === true
                          ? 'border-[#1c55e9] bg-blue-50 text-[#1c55e9]'
                          : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'
                        }`}
                    >
                      True
                    </button>
                    <button
                      onClick={() => setAnswers(prev => ({ ...prev, [q.question_id]: false }))}
                      className={`flex-1 py-4 rounded-xl border-2 text-sm font-bold transition ${answers[q.question_id] === false
                          ? 'border-[#1c55e9] bg-blue-50 text-[#1c55e9]'
                          : 'border-slate-200 bg-white text-slate-600 hover:border-slate-300'
                        }`}
                    >
                      False
                    </button>
                  </div>
                </div>
              ))}

            {/* Progress Banner */}
            <div className="bg-[#0c4aeb] text-white rounded-[20px] p-6 mt-8 shadow-md">
              <h3 className="font-bold text-[17px] mb-1.5">Almost Done!</h3>
              <p className="text-sm text-blue-100">
                You have answered {Object.values(answers).filter(a => a !== null).length}/{quiz.questions.length} questions. Review your progress before submitting to ensure accuracy.
              </p>
            </div>

            <div className="flex justify-center mt-8">
              <button
                onClick={handleSubmit}
                disabled={submitting}
                className="w-80 py-4 bg-[#0c4aeb] text-white rounded-xl font-bold text-base hover:bg-blue-700 transition disabled:opacity-60 flex items-center justify-center gap-2 shadow-md"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-5 w-5 animate-spin" /> Submitting...
                  </>
                ) : (
                  'Submit Quiz'
                )}
              </button>
            </div>
          </div>
        )}

        {/* RESULT VIEW */}
        {view === 'result' && result && (
          <div className="mx-auto space-y-8">
            {/* Main Result Card */}
            <div className={`bg-white rounded-[24px] p-10 shadow-sm border text-center ${result.result_status === 'passed' ? 'border-slate-100' : 'border-red-100 bg-[#fffafa]'
              }`}>
              <div className={`w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-6 ${result.result_status === 'passed' ? 'bg-green-50' : 'bg-[#fee2e2]'
                }`}>
                {result.result_status === 'passed' ? (
                  <Trophy className="h-10 w-10 text-green-500" />
                ) : (
                  <X className="h-10 w-10 text-[#dc2626]" strokeWidth={3} />
                )}
              </div>

              <h2 className={`text-3xl font-extrabold mb-2 ${result.result_status === 'passed' ? 'text-[#111827]' : 'text-[#b91c1c]'
                }`}>
                {result.result_status === 'passed' ? 'Congratulations! You Passed!' : 'Quiz Not Passed'}
              </h2>

              {result.result_status === 'passed' ? (
                <>
                  <p className="text-slate-500 mb-10">Excellent work. You've demonstrated a strong grasp of the fundamentals.</p>

                  <div className="max-w-md mx-auto">
                    <div className="flex justify-between items-end mb-2">
                      <span className="text-[11px] font-bold text-slate-500 tracking-wider">
                        FINAL SCORE: {result.score}/{result.total_marks}
                      </span>
                      <span className="text-xs font-bold text-green-500">
                        {Math.round((result.score / result.total_marks) * 100)}%
                      </span>
                    </div>
                    <div className="w-full h-3.5 bg-slate-100 rounded-full overflow-hidden mb-2">
                      <div
                        className="h-full rounded-full transition-all duration-1000 ease-out bg-green-500"
                        style={{ width: `${(result.score / result.total_marks) * 100}%` }}
                      />
                    </div>
                    <p className="text-[11px] text-slate-400 font-medium">
                      Minimum passing score: {result.passing_marks}/{result.total_marks} ({Math.round((result.passing_marks / result.total_marks) * 100)}%)
                    </p>
                  </div>
                </>
              ) : (
                <>
                  <div className="inline-flex items-center gap-1 bg-[#f1f5f9] px-4 py-1.5 rounded-full mb-8 mt-2">
                    <span className="text-[13px] text-[#94a3b8]">Score:</span>
                    <span className="text-[13px] font-bold text-[#b91c1c] mx-1">{result.score} / {result.total_marks}</span>
                    <span className="text-[13px] text-[#94a3b8]">(Passing: {result.passing_marks})</span>
                  </div>

                  <div className="max-w-[280px] mx-auto">
                    <div className="w-full h-2 bg-[#e2e8f0] rounded-full overflow-hidden mb-2 flex items-start">
                      <div
                        className="h-full bg-[#dc2626] rounded-full transition-all duration-1000 ease-out"
                        style={{ width: `${(result.score / result.total_marks) * 100}%` }}
                      />
                    </div>
                    <p className="text-[10px] text-slate-500 font-medium mt-1">
                      Your Score: {Math.round((result.score / result.total_marks) * 100)}% | Target: {Math.round((result.passing_marks / result.total_marks) * 100)}%
                    </p>
                  </div>
                </>
              )}
            </div>

            {/* Question Review Section */}
            <div>
              <div className="flex items-center gap-2 mb-4 mt-2">
                <BarChart className="h-5 w-5 text-blue-700" />
                <h3 className="text-lg font-extrabold text-[#111827]">Question Review</h3>
              </div>

              <div className="flex flex-col gap-4">
                {result.answers.map((a) => (
                  <div key={a.question_id} className="bg-white rounded-[16px] p-5 shadow-sm border border-slate-100">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-start gap-3">
                        {a.is_correct ? (
                          <div className="bg-green-50 rounded-full p-1 mt-0.5 shrink-0 flex items-center justify-center">
                            <CheckCircle className="h-4 w-4 text-green-500" />
                          </div>
                        ) : (
                          <div className="bg-[#fee2e2] rounded-full p-1 mt-0.5 shrink-0 flex items-center justify-center">
                            <XCircle className="h-4 w-4 text-[#dc2626]" />
                          </div>
                        )}
                        <p className="font-bold text-slate-800 text-[14px] leading-snug mt-0.5">{a.question_text}</p>
                      </div>
                      <span className="text-[10px] font-bold text-slate-400 mt-1">{a.marks_obtained}/{quiz?.questions.find(q => q.question_id === a.question_id)?.marks || '?'} marks</span>
                    </div>

                    {a.is_correct ? (
                      <div className="flex gap-4 ml-10">
                        <div className="flex-1 bg-green-50/50 border border-green-100 rounded-xl p-3">
                          <p className="text-[10px] text-slate-400 mb-0.5">Your answer:</p>
                          <p className="text-[13px] font-bold text-green-600">{a.given_answer ? 'True' : 'False'}</p>
                        </div>
                      </div>
                    ) : (
                      <div className="flex gap-4 ml-10">
                        <div className="flex-1 bg-red-50/50 border border-red-100 rounded-xl p-3">
                          <p className="text-[10px] text-slate-400 mb-0.5">Your answer:</p>
                          <p className="text-[13px] font-bold text-[#dc2626]">{a.given_answer ? 'True' : 'False'}</p>
                        </div>
                        <div className="flex-1 bg-blue-50/50 border border-blue-100 rounded-xl p-3">
                          <p className="text-[10px] text-slate-500 mb-0.5">Correct answer:</p>
                          <p className="text-[13px] font-bold text-[#2563eb]">{a.correct_answer ? 'True' : 'False'}</p>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Certificate Section */}
            {result.result_status === 'passed' && (
              <div className="bg-gradient-to-r from-[#5a86f9] to-[#91b3fa] rounded-[20px] p-8 flex items-center justify-between shadow-sm text-white mt-8">
                <div>
                  <h3 className="text-[19px] font-bold mb-1">Your Certificate is Ready!</h3>
                  <p className="text-blue-50 text-[13px] opacity-90">Access your official certification and share your achievement.</p>
                </div>
                <button
                  onClick={() => navigate('/student/certificates')}
                  className="bg-white text-[#4478f8] px-6 py-3 rounded-xl font-bold text-sm shadow-sm hover:bg-slate-50 transition"
                >
                  View Your Certificate
                </button>
              </div>
            )}

            {/* Bottom Actions */}
            <div className="flex justify-center gap-4 mt-8 pb-4">
              <button
                onClick={() => { setView('overview'); setResult(null); setCurrentAttempt(null); }}
                className="w-48 py-3.5 bg-[#0c4aeb] text-white rounded-full font-bold text-sm hover:bg-blue-700 transition shadow-sm flex items-center justify-center gap-2"
              >
                <RotateCcw className="h-4 w-4" /> Try Again
              </button>
              <button
                onClick={handleViewHistory}
                className="w-48 py-3.5 border border-[#2563eb] bg-white text-[#2563eb] rounded-full font-bold text-sm hover:bg-slate-50 transition shadow-sm flex items-center justify-center gap-2"
              >
                <List className="h-4 w-4" /> View All Attempts
              </button>
            </div>
          </div>
        )}

        {/* HISTORY VIEW */}
        {view === 'history' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-lg font-bold text-slate-900">Attempt History</h3>
              <button
                onClick={() => setView('overview')}
                className="text-sm font-semibold text-blue-600 hover:text-blue-700"
              >
                Back to Quiz
              </button>
            </div>

            {attempts.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-300 bg-white py-12 text-center text-slate-500">
                <HelpCircle className="h-10 w-10 mx-auto text-slate-300 mb-3" />
                <p className="text-sm">No attempts yet. Start your first quiz attempt!</p>
              </div>
            ) : (
              attempts.map((attempt) => (
                <div
                  key={attempt.attempt_id}
                  className={`rounded-xl border bg-white p-5 shadow-sm flex items-center justify-between cursor-pointer hover:shadow-md transition ${attempt.is_best_attempt ? 'border-amber-200' : 'border-slate-200'
                    }`}
                  onClick={() => handleViewAttemptResult(attempt.attempt_id)}
                >
                  <div className="flex items-center gap-4">
                    {attempt.is_best_attempt && (
                      <Star className="h-5 w-5 text-amber-500 shrink-0" />
                    )}
                    <div>
                      <p className="text-sm font-bold text-slate-900">
                        Score: {attempt.score !== null ? attempt.score : '—'}
                        {attempt.is_best_attempt && (
                          <span className="ml-2 text-xs font-semibold text-amber-600 bg-amber-50 px-2 py-0.5 rounded">Best</span>
                        )}
                      </p>
                      <p className="text-xs text-slate-500 mt-0.5">
                        {attempt.submitted_at ? formatDate(attempt.submitted_at) : 'In Progress'}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {attempt.result_status && (
                      <span className={`text-xs font-bold px-2 py-1 rounded ${attempt.result_status === 'passed'
                          ? 'bg-emerald-50 text-emerald-700'
                          : 'bg-red-50 text-red-700'
                        }`}>
                        {attempt.result_status === 'passed' ? 'Passed' : 'Failed'}
                      </span>
                    )}
                    <ChevronRight className="h-4 w-4 text-slate-400" />
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </>
  );
};

export default CourseQuiz;
