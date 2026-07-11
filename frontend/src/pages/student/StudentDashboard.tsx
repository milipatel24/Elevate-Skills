import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  BookOpen,
  CheckCircle,
  Award,
  ChevronRight,
  PlusCircle,
  Layers,
  TrendingUp
} from 'lucide-react';
import ExploreCourseCard from '@/components/common/ExploreCourseCard';
import CategoryCard from '@/components/common/CategoryCard';
import { enrollmentService } from '@/services/enrollmentService';
import { courseService } from '@/services/courseService';
import { certificateService } from '@/services/certificateService';
import { ROUTES } from '@/constants/routes';
import { getUser } from '@/utils/token';

interface Course {
  course_id: string;
  title: string;
  thumbnail_url: string | null;
  instructor_name: string | null;
  price?: number;
  level?: string;
  language?: string;
  duration_minutes?: number;
  short_description?: string | null;
}

interface Enrollment {
  enrollment_id: string;
  enrollment_status: string;
  progress_percentage: number;
  completed_at: string | null;
  enrolled_at: string | null;
  course: Course;
}

interface Category {
  category_id: string;
  category_name: string;
}

const StudentDashboard: React.FC = () => {
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [recommended, setRecommended] = useState<Course[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [certificateCount, setCertificateCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const navigate = useNavigate();
  const user = getUser();
  const userName = user?.full_name || 'Student';

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        setError('');

        // Fetch enrollments
        const enrollmentsResponse = await enrollmentService.getMyEnrollments();
        setEnrollments(enrollmentsResponse.data.data?.enrollments || []);

        // Fetch recommended (public courses)
        const recommendedResponse = await courseService.getPublicCourses({ limit: '4' });
        const recData = recommendedResponse.data.data || recommendedResponse.data;
        setRecommended(recData.items || []);

        // Fetch categories
        const categoriesResponse = await courseService.getCategories({ limit: '6' });
        const catData = categoriesResponse.data.data || categoriesResponse.data;
        setCategories(catData.items || []);

        // Fetch certificates count
        try {
          const certRes = await certificateService.getMyCertificates();
          setCertificateCount(certRes.data.data?.certificates?.length || 0);
        } catch {
          // Certificates may fail if none exist yet
        }

      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load dashboard data. Please try again.');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const enrolledCount = enrollments.length;
  const completedCount = enrollments.filter(e => e.progress_percentage === 100 || e.completed_at).length;
  const inProgressCount = enrolledCount - completedCount;

  // The latest or active course
  const currentEnrollment = enrollments.find(e => !e.completed_at) || (enrollments.length > 0 ? enrollments[0] : null);

  return (
    <>
      <div className="space-y-8 pb-10 mx-auto">
        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Welcome Banner */}
        <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-blue-600 via-blue-700 to-indigo-700 text-white shadow-lg flex flex-col md:flex-row items-center justify-between p-8 md:p-10">
          {/* Decorative elements */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-white/5 rounded-full -translate-y-1/2 translate-x-1/4" />
          <div className="absolute bottom-0 left-0 w-40 h-40 bg-white/5 rounded-full translate-y-1/2 -translate-x-1/4" />

          <div className="flex-1 md:pr-10 relative z-10">
            <h1 className="text-3xl font-bold mb-4">Welcome back, {userName}!</h1>
            {currentEnrollment ? (
              <>
                <p className="text-blue-100 text-base md:text-lg mb-8 max-w-xl">
                  You're making great progress in your "{currentEnrollment.course.title}" course. Ready to dive back in today?
                </p>
                <button
                  onClick={() => navigate(`/student/courses/${currentEnrollment.enrollment_id}`)}
                  className="flex items-center gap-2 rounded-lg bg-white px-6 py-3 font-semibold text-blue-600 transition hover:bg-blue-50 shadow-sm"
                >
                  Continue Learning <ChevronRight className="h-5 w-5" />
                </button>
              </>
            ) : (
              <>
                <p className="text-blue-100 text-base md:text-lg mb-8 max-w-xl">
                  Ready to start learning? Explore our catalog and find the perfect course for you.
                </p>
                <button
                  onClick={() => navigate(ROUTES.STUDENT_EXPLORE)}
                  className="flex items-center gap-2 rounded-lg bg-white px-6 py-3 font-semibold text-blue-600 transition hover:bg-blue-50 shadow-sm"
                >
                  Explore Courses <ChevronRight className="h-5 w-5" />
                </button>
              </>
            )}
          </div>

          {/* Welcome Banner Image/Thumbnail */}
          <div className="mt-8 md:mt-0 w-full md:w-[360px] h-[200px] rounded-xl overflow-hidden shadow-lg border-4 border-white/20 bg-slate-800 flex-shrink-0 relative z-10">
            {currentEnrollment?.course?.thumbnail_url ? (
              <img
                src={currentEnrollment.course.thumbnail_url}
                alt="Course Thumbnail"
                className="w-full h-full object-cover"
              />
            ) : (
              <div className="w-full h-full bg-gradient-to-br from-blue-800 to-indigo-900 flex items-center justify-center text-white/50">
                <BookOpen className="h-20 w-20" />
              </div>
            )}
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all hover:shadow-md">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-blue-100 text-blue-600">
              <BookOpen className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Enrolled</p>
              <p className="text-2xl font-bold text-slate-900">{loading ? '—' : enrolledCount}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all hover:shadow-md">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-amber-100 text-amber-600">
              <TrendingUp className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">In Progress</p>
              <p className="text-2xl font-bold text-slate-900">{loading ? '—' : inProgressCount}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all hover:shadow-md">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-emerald-100 text-emerald-600">
              <CheckCircle className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Completed</p>
              <p className="text-2xl font-bold text-slate-900">{loading ? '—' : completedCount}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all hover:shadow-md">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-purple-100 text-purple-600">
              <Award className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Certificates</p>
              <p className="text-2xl font-bold text-slate-900">{loading ? '—' : certificateCount}</p>
            </div>
          </div>
        </div>

        {/* Continue Learning */}
        <section>
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-800">Continue Learning</h2>
            {enrollments.length > 0 && (
              <button
                onClick={() => navigate(ROUTES.STUDENT_COURSES)}
                className="rounded bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700 hover:bg-slate-200 transition"
              >
                View All
              </button>
            )}
          </div>

          <div className="flex flex-col md:flex-row gap-6 p-6 rounded-2xl border-2 border-blue-100 bg-blue-50/30">
            {/* Active Course Card */}
            {currentEnrollment ? (
              <div
                onClick={() => navigate(`/student/courses/${currentEnrollment.enrollment_id}`)}
                className="flex w-full md:w-[340px] flex-col overflow-hidden rounded-xl bg-white shadow-sm border border-slate-100 flex-shrink-0 cursor-pointer transition-all hover:shadow-md group"
              >
                <div className="h-40 w-full bg-slate-200 overflow-hidden">
                  {currentEnrollment.course.thumbnail_url ? (
                    <img src={currentEnrollment.course.thumbnail_url} alt="" className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105" />
                  ) : (
                    <div className="h-full w-full bg-slate-800 flex items-center justify-center">
                      <Layers className="h-10 w-10 text-white/30" />
                    </div>
                  )}
                </div>
                <div className="p-4 flex flex-col flex-1">
                  <h3 className="font-bold text-slate-900 line-clamp-1">{currentEnrollment.course.title}</h3>
                  <p className="mt-1 text-xs text-slate-500">By {currentEnrollment.course.instructor_name || 'Instructor'}</p>

                  <div className="mt-6">
                    <div className="mb-2 flex items-center justify-between text-xs font-bold text-blue-600">
                      <span>{Math.round(currentEnrollment.progress_percentage)}% Complete</span>
                      <span className="text-slate-500 font-medium">Progress</span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-blue-600 transition-all duration-500"
                        style={{ width: `${currentEnrollment.progress_percentage}%` }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex h-[280px] w-full md:w-[340px] flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white text-slate-400 flex-shrink-0">
                <BookOpen className="h-10 w-10 mb-2 text-slate-300" />
                <span className="text-sm font-medium">No active courses</span>
              </div>
            )}

            {/* Empty Slot Card */}
            <div
              onClick={() => navigate(ROUTES.STUDENT_EXPLORE)}
              className="flex h-[280px] flex-1 flex-col items-center justify-center gap-3 rounded-xl border border-dashed border-slate-300 bg-white/50 text-slate-400 transition hover:bg-white hover:text-slate-500 hover:border-slate-400 cursor-pointer"
            >
              <PlusCircle className="h-8 w-8" />
              <span className="text-sm font-medium">Enroll in more courses to fill your dashboard</span>
            </div>
          </div>
        </section>

        {/* Popular Categories */}
        {categories.length > 0 && (
          <section>
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-800">Popular Categories</h2>
              <button
                onClick={() => navigate(ROUTES.STUDENT_EXPLORE)}
                className="text-sm font-semibold text-blue-600 hover:text-blue-700 transition"
              >
                See all categories
              </button>
            </div>

            <div className="flex flex-wrap gap-4">
              {categories.map((cat) => (
                <div key={cat.category_id} className="w-[200px]">
                  <CategoryCard
                    categoryId={cat.category_id}
                    categoryName={cat.category_name}
                    onClick={() => navigate(`${ROUTES.STUDENT_EXPLORE}?category_id=${cat.category_id}`)}
                  />
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Recommended for You */}
        <section>
          <div className="mb-4">
            <h2 className="text-lg font-bold text-slate-800">Recommended for You</h2>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
              {[1, 2, 3, 4].map(i => <div key={i} className="h-72 animate-pulse rounded-xl bg-white border border-slate-100 shadow-sm" />)}
            </div>
          ) : recommended.length === 0 ? (
            <div className="rounded-xl border border-slate-200 bg-white py-12 text-center text-slate-500 shadow-sm">
              No recommendations available at the moment.
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
              {recommended.slice(0, 4).map((course) => (
                <ExploreCourseCard key={course.course_id} course={course as any} />
              ))}
            </div>
          )}
        </section>

      </div>
    </>
  );
};

export default StudentDashboard;
