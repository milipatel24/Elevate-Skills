import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { enrollmentService } from '@/services/enrollmentService';
import { lessonContentService } from '@/services/lessonContentService';
import {
  ChevronDown, ChevronUp, CheckCircle, Circle, PlayCircle, FileText,
  ArrowLeft, MessageSquare, HelpCircle, Loader2, Play
} from 'lucide-react';

interface Lesson {
  lesson_id: string;
  title: string;
  sort_order: number;
  is_preview: boolean;
  is_completed: boolean;
}

interface Section {
  section_id: string;
  title: string;
  sort_order: number;
  lessons: Lesson[];
}

interface CourseDetail {
  course_id: string;
  title: string;
  thumbnail_url: string | null;
  instructor_name: string | null;
  level: string | null;
  language: string | null;
  duration_minutes: number | null;
  category: string | null;
  sections: Section[];
}

interface EnrollmentDetail {
  enrollment_id: string;
  enrollment_status: string;
  progress_percentage: number;
  completed_at: string | null;
  enrolled_at: string | null;
  course: CourseDetail;
}

interface VideoContent {
  video_url: string;
  video_source: string | null;
  duration_seconds: number | null;
  thumbnail_url: string | null;
}

interface ArticleContent {
  content: string;
}

const CoursePlayer: React.FC = () => {
  const { enrollmentId } = useParams<{ enrollmentId: string }>();
  const navigate = useNavigate();

  const getMediaUrl = (url: string | null | undefined) => {
    if (!url) return undefined;
    if (url.startsWith('http')) return url;
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
    return `${baseUrl}${url.startsWith('/') ? '' : '/'}${url}`;
  };

  const [enrollment, setEnrollment] = useState<EnrollmentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Currently selected lesson
  const [activeLessonId, setActiveLessonId] = useState<string | null>(null);
  const [lessonContent, setLessonContent] = useState<{ type: 'video' | 'article'; data: VideoContent | ArticleContent } | null>(null);
  const [contentLoading, setContentLoading] = useState(false);
  const [contentError, setContentError] = useState('');

  // Progress data
  const [progressData, setProgressData] = useState<{ total_lessons: number; completed_lessons: number; progress_percentage: number } | null>(null);

  // Sidebar section toggles
  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({});

  // Loading state for mark complete/incomplete
  const [markingLesson, setMarkingLesson] = useState<string | null>(null);

  const fetchEnrollment = useCallback(async () => {
    try {
      setLoading(true);
      setError('');
      const res = await enrollmentService.getEnrollmentDetail(enrollmentId!);
      const data: EnrollmentDetail = res.data.data || res.data;
      setEnrollment(data);

      // Expand all sections by default
      const expanded: Record<string, boolean> = {};
      data.course.sections?.forEach(s => { expanded[s.section_id] = true; });
      setExpandedSections(expanded);

      // Select first lesson if none selected
      if (!activeLessonId && data.course.sections?.length > 0) {
        const firstSection = data.course.sections[0];
        if (firstSection.lessons?.length > 0) {
          setActiveLessonId(firstSection.lessons[0].lesson_id);
        }
      }

      // Fetch progress
      try {
        const progRes = await enrollmentService.getProgress(enrollmentId!);
        const progData = progRes.data.data || progRes.data;
        setProgressData({
          total_lessons: progData.total_lessons,
          completed_lessons: progData.completed_lessons,
          progress_percentage: progData.progress_percentage,
        });
      } catch {
        // Non-critical
      }

    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load course content.');
    } finally {
      setLoading(false);
    }
  }, [enrollmentId, activeLessonId]);

  useEffect(() => {
    if (enrollmentId) fetchEnrollment();
  }, [enrollmentId]);

  // Fetch lesson content when active lesson changes
  useEffect(() => {
    if (!activeLessonId) return;

    const fetchContent = async () => {
      setContentLoading(true);
      setContentError('');
      setLessonContent(null);

      // Try video first, then article
      try {
        const videoRes = await lessonContentService.getVideo(activeLessonId);
        const videoData = videoRes.data.data || videoRes.data;
        setLessonContent({ type: 'video', data: videoData });
        return;
      } catch {
        // No video, try article
      }

      try {
        const articleRes = await lessonContentService.getArticle(activeLessonId);
        const articleData = articleRes.data.data || articleRes.data;
        setLessonContent({ type: 'article', data: articleData });
        return;
      } catch {
        // No content available
      }

      setContentError('No content available for this lesson yet.');
      setContentLoading(false);
    };

    fetchContent().finally(() => setContentLoading(false));
  }, [activeLessonId]);

  const handleMarkComplete = async (lessonId: string, currentlyCompleted: boolean) => {
    if (!enrollmentId) return;
    setMarkingLesson(lessonId);
    try {
      if (currentlyCompleted) {
        await enrollmentService.markLessonIncomplete(enrollmentId, lessonId);
      } else {
        await enrollmentService.markLessonComplete(enrollmentId, lessonId);
      }
      // Refresh enrollment data
      const res = await enrollmentService.getEnrollmentDetail(enrollmentId);
      const data: EnrollmentDetail = res.data.data || res.data;
      setEnrollment(data);

      // Refresh progress
      try {
        const progRes = await enrollmentService.getProgress(enrollmentId);
        const progData = progRes.data.data || progRes.data;
        setProgressData({
          total_lessons: progData.total_lessons,
          completed_lessons: progData.completed_lessons,
          progress_percentage: progData.progress_percentage,
        });
      } catch {
        // Non-critical
      }
    } catch {
      // Silently fail
    } finally {
      setMarkingLesson(null);
    }
  };

  const toggleSection = (sectionId: string) => {
    setExpandedSections(prev => ({ ...prev, [sectionId]: !prev[sectionId] }));
  };

  // Find active lesson details
  const activeLesson = enrollment?.course.sections
    ?.flatMap(s => s.lessons)
    .find(l => l.lesson_id === activeLessonId);

  if (loading) {
    return (
      <div className="flex h-screen w-full items-center justify-center bg-slate-50">
        <Loader2 className="h-10 w-10 animate-spin text-blue-600" />
      </div>
    );
  }

  if (error || !enrollment) {
    return (
      <div className="flex h-screen w-full flex-col items-center justify-center bg-slate-50 text-center">
        <FileText className="h-16 w-16 text-slate-300 mb-4" />
        <h2 className="text-xl font-bold text-slate-900 mb-2">Course Not Found</h2>
        <p className="text-sm text-red-600 mb-6">{error || 'Unable to load this course.'}</p>
        <button
          onClick={() => navigate('/student/courses')}
          className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition"
        >
          Back to My Courses
        </button>
      </div>
    );
  }

  const progress = progressData?.progress_percentage ?? enrollment.progress_percentage;

  return (
    <div className="flex h-screen w-full bg-slate-50 font-sans text-slate-800 overflow-hidden">

      {/* Sidebar - Course Content */}
      <aside className="w-[340px] shrink-0 border-r border-slate-200 bg-white flex flex-col h-full hidden lg:flex z-10 shadow-sm">
        <div className="p-6 border-b border-slate-100 shrink-0">
          <h2 className="text-xl font-extrabold text-slate-900">Course Content</h2>
        </div>

        <div className="flex-1 overflow-y-auto custom-scrollbar">
          {enrollment.course.sections
            ?.sort((a, b) => a.sort_order - b.sort_order)
            .map((section) => (
              <div key={section.section_id} className="border-b border-slate-100 last:border-b-0">
                <button
                  onClick={() => toggleSection(section.section_id)}
                  className="w-full flex items-center justify-between px-6 py-5 hover:bg-slate-50 transition text-left group"
                >
                  <h3 className="text-[15px] font-bold text-slate-800 group-hover:text-blue-600 transition">{section.title}</h3>
                  {expandedSections[section.section_id] ? (
                    <ChevronUp className="h-4 w-4 text-blue-600 shrink-0" />
                  ) : (
                    <ChevronDown className="h-4 w-4 text-slate-400 shrink-0 group-hover:text-slate-600" />
                  )}
                </button>

                {expandedSections[section.section_id] && (
                  <div className="pb-3 px-2">
                    {section.lessons
                      .sort((a, b) => a.sort_order - b.sort_order)
                      .map((lesson) => {
                        const isActive = activeLessonId === lesson.lesson_id;
                        return (
                          <button
                            key={lesson.lesson_id}
                            onClick={() => setActiveLessonId(lesson.lesson_id)}
                            className={`w-full flex items-start gap-4 p-4 rounded-xl text-left transition group ${
                              isActive
                                ? 'bg-blue-50/80'
                                : 'hover:bg-slate-50'
                            }`}
                          >
                            <div className="mt-0.5 shrink-0">
                              {lesson.is_completed ? (
                                <div className="h-5 w-5 rounded-full bg-blue-600 text-white flex items-center justify-center">
                                  <CheckCircle className="h-3.5 w-3.5" />
                                </div>
                              ) : (
                                <Circle className={`h-5 w-5 ${isActive ? 'text-blue-600' : 'text-slate-400'}`} />
                              )}
                            </div>

                            <div className="flex-1 min-w-0">
                              <span className={`block text-sm font-bold truncate ${
                                isActive ? 'text-blue-700' : 'text-slate-700 group-hover:text-slate-900'
                              }`}>
                                {lesson.title}
                              </span>
                              <div className="flex items-center gap-1.5 mt-1.5 text-[11px] font-medium text-slate-500">
                                <PlayCircle className="h-3.5 w-3.5" />
                                <span>Lesson {lesson.sort_order}</span>
                              </div>
                            </div>
                          </button>
                        );
                      })}
                  </div>
                )}
              </div>
            ))}

          {(!enrollment.course.sections || enrollment.course.sections.length === 0) && (
            <div className="p-8 text-center text-slate-400 text-sm">
              No content available yet.
            </div>
          )}
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col h-full bg-slate-50/50 relative overflow-hidden">
        {/* Header */}
        <header className="h-[76px] px-8 flex items-center justify-between border-b border-slate-200 bg-white shrink-0 shadow-sm z-10">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/student/courses')}
              className="text-slate-500 hover:text-slate-900 transition flex items-center justify-center h-8 w-8 rounded-full hover:bg-slate-100"
            >
              <ArrowLeft className="h-5 w-5" />
            </button>
            <h1 className="text-xl font-bold text-slate-900">{enrollment.course.title}</h1>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to={`/student/courses/${enrollmentId}/quiz`}
              className="flex items-center gap-2 border border-slate-200 bg-white text-slate-700 px-5 py-2.5 rounded-lg text-sm font-bold hover:bg-slate-50 hover:border-slate-300 transition shadow-sm"
            >
              <HelpCircle className="h-4 w-4 text-slate-400" /> Quiz
            </Link>
            <Link
              to={`/student/courses/${enrollment.course.course_id}/chat`}
              className="flex items-center gap-2 bg-slate-900 text-white px-5 py-2.5 rounded-lg text-sm font-bold hover:bg-slate-800 transition shadow-sm"
            >
              <MessageSquare className="h-4 w-4" /> AI Tutor
            </Link>
          </div>
        </header>

        {/* Scrollable Content */}
        <div className="flex-1 overflow-y-auto px-4 sm:px-8 lg:px-12 py-8">
          <div className="max-w-[1000px] mx-auto w-full space-y-6">

            {/* Progress Bar */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-[13px] font-bold text-slate-500">
                <span>Overall Progress</span>
                <span className="text-blue-600">{Math.round(progress)}% Complete</span>
              </div>
              <div className="w-full h-1.5 bg-slate-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-blue-600 rounded-full transition-all duration-700 ease-out"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>

            {/* Video / Article Player Area */}
            <div className="relative">
              <div className="rounded-2xl overflow-hidden border border-blue-200/60 shadow-lg bg-slate-900 aspect-video relative group">
                {contentLoading ? (
                  <div className="absolute inset-0 flex items-center justify-center bg-slate-900">
                    <Loader2 className="h-10 w-10 animate-spin text-blue-500" />
                  </div>
                ) : contentError ? (
                  <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900 text-center p-6">
                    <FileText className="h-16 w-16 text-slate-600 mb-4" />
                    <p className="text-sm text-slate-400">{contentError}</p>
                  </div>
                ) : lessonContent?.type === 'video' ? (
                  <video
                    key={activeLessonId}
                    controls
                    autoPlay
                    className="w-full h-full object-contain bg-black"
                    poster={getMediaUrl((lessonContent.data as VideoContent).thumbnail_url)}
                    src={getMediaUrl((lessonContent.data as VideoContent).video_url)}
                  >
                    Your browser does not support the video element.
                  </video>
                ) : lessonContent?.type === 'article' ? (
                  <div className="absolute inset-0 bg-white overflow-y-auto p-8 lg:p-12">
                    <div
                      className="prose prose-slate prose-blue max-w-none prose-headings:font-bold prose-a:text-blue-600"
                      dangerouslySetInnerHTML={{ __html: (lessonContent.data as ArticleContent).content }}
                    />
                  </div>
                ) : (
                  <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900 text-center p-6">
                    <Play className="h-16 w-16 text-slate-600 mb-4 opacity-50" />
                    <h2 className="text-xl font-bold text-slate-300 mb-2">Select a Lesson</h2>
                    <p className="text-sm text-slate-500">Choose a lesson from the sidebar to start learning.</p>
                  </div>
                )}
              </div>
            </div>

            {/* Bottom Lesson Card */}
            {activeLesson && (
              <div className="rounded-2xl bg-white p-6 shadow-sm border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-6">
                <div>
                  <h2 className="text-2xl font-extrabold text-slate-900">{activeLesson.title}</h2>
                  <p className="text-sm font-medium text-slate-500 mt-1">
                    Lesson {activeLesson.sort_order}
                  </p>
                </div>

                <button
                  onClick={() => handleMarkComplete(activeLesson.lesson_id, activeLesson.is_completed)}
                  disabled={markingLesson === activeLesson.lesson_id}
                  className={`flex items-center justify-center gap-2 rounded-xl px-6 py-3 text-sm font-bold transition shrink-0 w-full sm:w-auto ${
                    activeLesson.is_completed
                      ? 'bg-emerald-50 text-emerald-700 hover:bg-emerald-100'
                      : 'bg-blue-600 text-white hover:bg-blue-700 shadow-sm'
                  } disabled:opacity-60`}
                >
                  {markingLesson === activeLesson.lesson_id ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : activeLesson.is_completed ? (
                    <>
                      <CheckCircle className="h-4 w-4" /> Completed
                    </>
                  ) : (
                    <>
                      <CheckCircle className="h-4 w-4 opacity-50" /> Mark as Complete
                    </>
                  )}
                </button>
              </div>
            )}

          </div>
        </div>
      </main>

      {/* Mobile Sidebar overlay (hidden on lg) */}
      <div className="fixed inset-0 bg-slate-900/50 z-40 lg:hidden hidden">
        {/* Placeholder for mobile drawer implementation if needed */}
      </div>
    </div>
  );
};

export default CoursePlayer;
