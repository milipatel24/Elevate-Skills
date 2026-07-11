import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import CourseCard from '@/components/common/CourseCard';
import { enrollmentService } from '@/services/enrollmentService';
import { BookOpen } from 'lucide-react';
import { ROUTES } from '@/constants/routes';
import Pagination from '@/components/common/Pagination';

interface Course {
  course_id: string;
  title: string;
  thumbnail_url: string | null;
  instructor_name: string | null;
  category?: string | null;
}

interface Enrollment {
  enrollment_id: string;
  enrollment_status: string;
  progress_percentage: number;
  completed_at: string | null;
  enrolled_at: string | null;
  course: Course;
}

const MyCourses: React.FC = () => {
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('All Courses');

  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 6;

  const navigate = useNavigate();

  useEffect(() => {
    const fetchEnrollments = async () => {
      try {
        setLoading(true);
        setError('');
        const response = await enrollmentService.getMyEnrollments();
        setEnrollments(response.data.data?.enrollments || []);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load your courses. Please try again.');
      } finally {
        setLoading(false);
      }
    };

    fetchEnrollments();
  }, []);

  // Filter enrollments based on active tab
  const filteredEnrollments = enrollments.filter(enrollment => {
    if (activeTab === 'All Courses') return true;
    if (activeTab === 'In Progress') return enrollment.progress_percentage < 100 && !enrollment.completed_at;
    if (activeTab === 'Completed') return enrollment.progress_percentage === 100 || enrollment.completed_at;
    return true;
  });

  const totalPages = Math.ceil(filteredEnrollments.length / itemsPerPage);
  const currentEnrollments = filteredEnrollments.slice((currentPage - 1) * itemsPerPage, currentPage * itemsPerPage);



  // Only show tabs backed by the API
  const tabs = ['All Courses', 'In Progress', 'Completed'];

  return (
    <>
      <div className="space-y-6 pb-10 mx-auto">
        <h1 className="text-2xl font-bold text-slate-900">My Learning</h1>

        {/* Tabs */}
        <div className="border-b border-slate-200">
          <nav className="-mb-px flex space-x-8">
            {tabs.map((tab) => (
              <button
                key={tab}
                onClick={() => {
                  setActiveTab(tab);
                  setCurrentPage(1);
                }}
                className={`whitespace-nowrap border-b-2 py-4 px-1 text-sm font-semibold transition-colors ${activeTab === tab
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-slate-500 hover:border-slate-300 hover:text-slate-700'
                  }`}
              >
                {tab}
                {tab === 'All Courses' && !loading && (
                  <span className="ml-2 rounded-full bg-slate-100 px-2 py-0.5 text-xs font-bold text-slate-600">
                    {enrollments.length}
                  </span>
                )}
              </button>
            ))}
          </nav>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Course Grid */}
        {loading ? (
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map(i => (
              <div key={i} className="h-80 animate-pulse rounded-xl border border-slate-100 bg-white shadow-sm" />
            ))}
          </div>
        ) : filteredEnrollments.length === 0 ? (
          <div className="flex h-64 flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white text-center shadow-sm">
            <BookOpen className="h-12 w-12 text-slate-300 mb-3" />
            <h3 className="mb-2 text-lg font-bold text-slate-900">No courses found</h3>
            <p className="text-sm text-slate-500 mb-6">
              {activeTab === 'All Courses'
                ? "You haven't enrolled in any courses yet."
                : `You don't have any courses in "${activeTab}".`}
            </p>
            {activeTab === 'All Courses' && (
              <button
                onClick={() => navigate(ROUTES.STUDENT_EXPLORE)}
                className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700"
              >
                Browse Catalog
              </button>
            )}
          </div>
        ) : (
          <div className="space-y-8">
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {currentEnrollments.map((enrollment) => (
                <CourseCard
                  key={enrollment.enrollment_id}
                  title={enrollment.course.title}
                  thumbnailUrl={enrollment.course.thumbnail_url}
                  instructorName={enrollment.course.instructor_name}
                  progressPercentage={enrollment.progress_percentage}
                  categoryName={enrollment.course.category || undefined}

                  showContinueButton={true}
                  onClick={() => navigate(`/student/courses/${enrollment.enrollment_id}`)}
                />
              ))}
            </div>

            {totalPages > 1 && (
              <Pagination
                page={currentPage}
                totalPages={totalPages}
                onPageChange={setCurrentPage}
              />
            )}
          </div>
        )}
      </div>
    </>
  );
};

export default MyCourses;
