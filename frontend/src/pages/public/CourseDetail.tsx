import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import Navbar from '@/components/layout/Navbar';
import { courseService } from '@/services/courseService';
import { enrollmentService } from '@/services/enrollmentService';
import { Clock, Video, Layers, Infinity, Award, PlayCircle, ExternalLink, FileText } from 'lucide-react';
import { getUser } from '@/utils/token';
import ExploreCourseCard from '@/components/common/ExploreCourseCard';

interface Course {
  course_id: string;
  title: string;
  description: string | null;
  short_description: string | null;
  thumbnail_url: string | null;
  instructor_id: string;
  price: number | null;
  discount_percentage: number | null;
  level: string | null;
  language: string | null;
  duration_minutes: number | null;
  updated_at: string | null;
  published_at: string | null;
}

interface Instructor {
  instructor_profile_id: string;
  full_name: string;
  profile_image: string | null;
  qualification: string | null;
  expertise: string | null;
  experience_years: number | null;
  bio: string | null;
  linkedin_url: string | null;
}

interface CurriculumLesson {
  lesson_id: string;
  title: string;
  is_preview: boolean;
  content_type: string | null;
}

interface CurriculumSection {
  section_id: string;
  title: string;
  description: string | null;
  lessons: CurriculumLesson[];
}

const CourseDetail: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();
  const user = getUser();

  const [course, setCourse] = useState<Course | null>(null);
  const [instructor, setInstructor] = useState<Instructor | null>(null);
  const [relatedCourses, setRelatedCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isEnrolled, setIsEnrolled] = useState(false);
  const [enrollmentId, setEnrollmentId] = useState<string | null>(null);
  const [enrollLoading, setEnrollLoading] = useState(false);
  const [enrollError, setEnrollError] = useState('');
  const [activeTab, setActiveTab] = useState('Description');
  const [curriculum, setCurriculum] = useState<CurriculumSection[]>([]);

  useEffect(() => {
    const fetchCourseData = async () => {
      try {
        setLoading(true);
        setError('');

        // Fetch course details
        const res = await courseService.getPublicCourseDetail(courseId!);
        const courseData = res.data.data || res.data;
        setCourse(courseData);

        if (courseData.instructor_id) {
          try {
            const instRes = await courseService.getPublicInstructor(courseData.instructor_id);
            setInstructor(instRes.data.data || instRes.data);
          } catch {
            // Instructor profile may not exist
          }
        }

        // Fetch curriculum
        try {
          const currRes = await courseService.getPublicCourseCurriculum(courseId!);
          setCurriculum(currRes.data.data || currRes.data || []);
        } catch {
          // Non-critical
        }

        // Fetch related courses
        try {
          const relatedRes = await courseService.getPublicCourses({ limit: '4' });
          const relatedData = relatedRes.data.data?.items || relatedRes.data.items || [];
          setRelatedCourses(relatedData.filter((c: Course) => c.course_id !== courseId).slice(0, 3));
        } catch {
          // Non-critical
        }

        // Check enrollment status if logged in as student
        if (user && user.role === 'student') {
          try {
            const enrollRes = await enrollmentService.getEnrollmentStatus(courseId!);
            const enrollData = enrollRes.data.data || enrollRes.data;
            if (enrollData.is_enrolled) {
              setIsEnrolled(true);
              setEnrollmentId(enrollData.enrollment_id || null);
            }
          } catch {
            // Not enrolled or error checking — ignore
          }
        }
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load course details.');
      } finally {
        setLoading(false);
      }
    };

    if (courseId) fetchCourseData();
  }, [courseId]);

  const handleEnroll = async () => {
    if (!user) {
      navigate('/login');
      return;
    }
    if (user.role !== 'student') {
      setEnrollError('Only students can enroll in courses.');
      return;
    }
    if (isEnrolled && enrollmentId) {
      navigate(`/student/courses/${enrollmentId}`);
      return;
    }

    try {
      setEnrollLoading(true);
      setEnrollError('');
      const res = await enrollmentService.enrollInCourse(courseId!);
      const data = res.data.data || res.data;

      // Check if payment is required
      if (data.payment_required) {
        setEnrollError(data.message || 'Payment is required for this course. Payment gateway is not yet available.');
        return;
      }

      setIsEnrolled(true);
      if (data.enrollment_id) {
        setEnrollmentId(data.enrollment_id);
        navigate(`/student/courses/${data.enrollment_id}`);
      } else {
        navigate('/student/courses');
      }
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      const data = err.response?.data?.data || err.response?.data;

      // Handle PaymentRequiredResponse (402 or similar)
      if (data?.payment_required) {
        setEnrollError(data.message || 'Payment is required for this course.');
      } else {
        setEnrollError(typeof detail === 'string' ? detail : 'Failed to enroll. Please try again.');
      }
    } finally {
      setEnrollLoading(false);
    }
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'Recently';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex items-center justify-center">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-600 border-t-transparent"></div>
        </div>
      </div>
    );
  }

  if (error || !course) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex flex-col items-center justify-center p-8 text-center">
          <Layers className="h-16 w-16 text-slate-300 mb-4" />
          <h2 className="text-xl font-bold text-slate-900 mb-2">Course Not Found</h2>
          <p className="text-sm text-red-600 mb-6">{error || 'The course you are looking for does not exist.'}</p>
          <button
            onClick={() => navigate('/student/explore')}
            className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition"
          >
            Browse Courses
          </button>
        </div>
      </div>
    );
  }

  const finalPrice = course.price
    ? course.discount_percentage
      ? course.price * (1 - course.discount_percentage / 100)
      : course.price
    : 0;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans text-slate-800">
      <Navbar />

      {/* Header Banner */}
      <div className="bg-slate-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-8 py-10 lg:py-16">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2 space-y-6">

              {/* Breadcrumbs */}
              <div className="text-sm font-semibold text-blue-400 flex items-center gap-2">
                <Link to="/student/explore" className="hover:text-blue-300">Browse Courses</Link>
                <span className="text-slate-500">{'>'}</span>
                <span>{course.level || 'All Levels'}</span>
              </div>

              <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold leading-tight">
                {course.title}
              </h1>

              {course.short_description && (
                <p className="text-lg text-slate-300 max-w-2xl">
                  {course.short_description}
                </p>
              )}

              <div className="flex flex-wrap items-center gap-4 text-sm font-medium text-slate-400">
                <span>Last updated {formatDate(course.updated_at || course.published_at)}</span>
                {course.language && (
                  <span className="flex items-center gap-1"><Clock className="h-3 w-3" /> {course.language}</span>
                )}
                {course.level && (
                  <span className="rounded bg-white/10 px-2 py-1 text-xs font-bold uppercase tracking-wider text-blue-300">
                    {course.level}
                  </span>
                )}
              </div>

            </div>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="max-w-7xl mx-auto px-4 sm:px-8 py-10 flex flex-col lg:flex-row gap-10">

        {/* Left Column - Details */}
        <div className="flex-1 space-y-10">

          {/* Tabs - only Description and Curriculum (Reviews not backed by API) */}
          <div className="border-b border-slate-200 flex space-x-8">
            {['Description', 'Curriculum'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`pb-4 text-sm font-bold transition-colors ${activeTab === tab ? 'border-b-2 border-blue-600 text-blue-700' : 'text-slate-500 hover:text-slate-800'
                  }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {activeTab === 'Description' && (
            <div className="space-y-10">
              <div>
                <h2 className="text-xl font-bold mb-4">Description</h2>
                <div className="prose prose-slate max-w-none text-sm text-slate-600 whitespace-pre-wrap">
                  {course.description || "No detailed description provided for this course."}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'Curriculum' && (
            <div>
              <h2 className="text-xl font-bold mb-4">Course Curriculum</h2>
              {curriculum.length > 0 ? (
                <div className="space-y-4">
                  {curriculum.map((section, idx) => (
                    <div key={section.section_id} className="rounded-xl border border-slate-200 bg-white overflow-hidden shadow-sm">
                      <div className="bg-slate-50 p-5 border-b border-slate-200">
                        <h3 className="font-bold text-slate-800">Section {idx + 1}: {section.title}</h3>
                        {section.description && <p className="text-sm text-slate-500 mt-1">{section.description}</p>}
                      </div>
                      <div className="divide-y divide-slate-100">
                        {section.lessons.length > 0 ? (
                          section.lessons.map((lesson, lIdx) => (
                            <div key={lesson.lesson_id} className="p-4 flex items-center justify-between hover:bg-slate-50 transition">
                              <div className="flex items-center gap-3">
                                {lesson.content_type === 'video' ? (
                                  <Video className="h-4 w-4 text-slate-400" />
                                ) : lesson.content_type === 'article' ? (
                                  <FileText className="h-4 w-4 text-slate-400" />
                                ) : (
                                  <PlayCircle className="h-4 w-4 text-slate-400" />
                                )}
                                <span className="text-sm font-medium text-slate-700">{lIdx + 1}. {lesson.title}</span>
                              </div>
                              {lesson.is_preview && (
                                <span className="text-[10px] font-bold text-blue-700 bg-blue-100 px-2 py-1 rounded-full uppercase tracking-wider">Preview</span>
                              )}
                            </div>
                          ))
                        ) : (
                          <div className="p-4 text-sm text-slate-500 italic">No lessons in this section.</div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-slate-500">
                  <Layers className="h-10 w-10 mx-auto text-slate-300 mb-3" />
                  <p>Curriculum is currently empty.</p>
                </div>
              )}
            </div>
          )}

          {/* Instructor Card */}
          {instructor && (
            <div className="pt-8">
              <h2 className="text-xl font-bold mb-4">Your Instructor</h2>
              <div
                className="rounded-xl border border-slate-200 bg-white p-6 flex items-start gap-5 shadow-sm cursor-pointer hover:shadow-md transition-shadow"
                onClick={() => navigate(`/instructors/${instructor.instructor_profile_id}`)}
              >
                <div className="h-16 w-16 rounded-full bg-slate-200 shrink-0 overflow-hidden">
                  {instructor.profile_image ? (
                    <img src={instructor.profile_image} alt={instructor.full_name} className="h-full w-full object-cover" />
                  ) : (
                    <img src={`https://ui-avatars.com/api/?name=${encodeURIComponent(instructor.full_name)}&background=random`} alt={instructor.full_name} className="h-full w-full object-cover" />
                  )}
                </div>
                <div className="flex-1">
                  <h3 className="font-bold text-lg text-blue-700 hover:text-blue-800 transition-colors">{instructor.full_name}</h3>
                  {instructor.expertise && (
                    <p className="text-xs text-slate-500 font-medium mb-2 uppercase tracking-wide">
                      {instructor.expertise}
                    </p>
                  )}
                  {instructor.bio && (
                    <p className="text-sm text-slate-600 line-clamp-3 whitespace-pre-wrap">
                      {instructor.bio}
                    </p>
                  )}
                  <span className="text-xs text-blue-600 font-semibold mt-2 inline-flex items-center gap-1">
                    View Full Profile <ExternalLink className="h-3 w-3" />
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Related Courses */}
          {relatedCourses.length > 0 && (
            <div className="pt-10 border-t border-slate-200">
              <h2 className="text-xl font-bold mb-6">Students also viewed</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
                {relatedCourses.map((c) => (
                  <ExploreCourseCard
                    key={c.course_id}
                    course={c as any}
                    onClick={() => {
                      navigate(`/courses/${c.course_id}`);
                      window.scrollTo(0, 0);
                    }}
                  />
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Right Sidebar - Sticky Floating Card */}
        <div className="w-full lg:w-[380px] lg:-mt-64 relative z-10 shrink-0">
          <div className="sticky top-24 rounded-2xl border border-slate-200 bg-white shadow-xl overflow-hidden flex flex-col">

            {/* Thumbnail */}
            <div className="h-[220px] w-full bg-slate-900 relative">
              {course.thumbnail_url ? (
                <img src={course.thumbnail_url} alt="Course" className="w-full h-full object-cover" />
              ) : (
                <div className="w-full h-full bg-slate-800 flex items-center justify-center">
                  <PlayCircle className="h-16 w-16 text-white/50" />
                </div>
              )}
            </div>

            {/* Pricing & Actions */}
            <div className="p-6 flex flex-col border-b border-slate-100">
              <div className="flex items-end gap-3 mb-6">
                <span className="text-4xl font-extrabold text-slate-900">
                  {finalPrice > 0 ? `₹ ${Number(finalPrice).toFixed(2)}` : 'Free'}
                </span>
                {course.discount_percentage && course.price && course.discount_percentage > 0 && (
                  <>
                    <span className="text-lg font-medium text-slate-400 line-through mb-1">
                      ₹{course.price.toFixed(2)}
                    </span>
                    <span className="text-sm font-bold text-red-600 bg-red-50 px-2 py-1 rounded mb-1">
                      {Math.round(course.discount_percentage)}% OFF
                    </span>
                  </>
                )}
              </div>

              {enrollError && (
                <div className="mb-4 rounded-lg bg-amber-50 border border-amber-200 p-3 text-sm text-amber-700">
                  {enrollError}
                </div>
              )}

              <button
                onClick={handleEnroll}
                disabled={enrollLoading}
                className="w-full py-4 bg-blue-600 text-white rounded-xl font-bold text-lg shadow-md hover:bg-blue-700 hover:shadow-lg transition-all disabled:opacity-70 flex justify-center items-center gap-2 mb-3"
              >
                {enrollLoading ? (
                  <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                ) : isEnrolled ? (
                  'Go to Course'
                ) : (
                  'Enroll Now'
                )}
              </button>
            </div>

            {/* Course Includes */}
            <div className="p-6 bg-slate-50/50">
              <h4 className="font-bold text-sm text-slate-900 mb-4">This course includes:</h4>
              <ul className="space-y-3">
                <li className="flex items-center gap-3 text-sm text-slate-600">
                  <Video className="h-4 w-4 text-slate-400 shrink-0" />
                  <span>{course.duration_minutes ? `${Math.floor(course.duration_minutes / 60)} hours on-demand video` : 'On-demand video'}</span>
                </li>
                <li className="flex items-center gap-3 text-sm text-slate-600">
                  <Infinity className="h-4 w-4 text-slate-400 shrink-0" />
                  <span>Full lifetime access</span>
                </li>
                <li className="flex items-center gap-3 text-sm text-slate-600">
                  <Award className="h-4 w-4 text-slate-400 shrink-0" />
                  <span>Certificate of completion</span>
                </li>
              </ul>
            </div>

          </div>
        </div>

      </div>
    </div>
  );
};

export default CourseDetail;
