import React, { useState, useEffect } from 'react';
import { BookOpen, Users, HelpCircle, PlusCircle } from 'lucide-react';
import Button from '@/components/ui/Button';
import CourseCard from '@/components/common/CourseCard';
import { useNavigate, Link } from 'react-router-dom';
import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';
import { fetchInstructorStats, type InstructorStats } from '@/api/instructor';

interface Course {
  course_id: string;
  title: string;
  thumbnail_url: string | null;
  price: number | null;
}

const InstructorDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [courses, setCourses] = useState<Course[]>([]);
  const [dashboardStats, setDashboardStats] = useState<InstructorStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        setLoading(true);
        setError('');

        const [coursesResponse, statsData] = await Promise.all([
          axiosInstance.get(ENDPOINTS.INSTRUCTOR.COURSES),
          fetchInstructorStats()
        ]);

        const data = coursesResponse.data.data?.items || coursesResponse.data.items || [];
        setCourses(data);
        setDashboardStats(statsData);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load dashboard data.');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const stats = [
    { label: 'Total Courses', value: dashboardStats?.total_courses?.toString() || '0', icon: BookOpen, color: 'text-blue-600', bg: 'bg-blue-100' },
    { label: 'Total Students', value: dashboardStats?.total_students?.toString() || '0', icon: Users, color: 'text-purple-600', bg: 'bg-purple-100' },
    { label: 'Total Quizzes', value: dashboardStats?.total_quizzes?.toString() || '0', icon: HelpCircle, color: 'text-green-600', bg: 'bg-green-100' },
  ];

  return (
    <>
      <div className="space-y-8">

        {/* Header Actions */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Instructor Overview</h2>
            <p className="text-slate-500">Monitor your courses, students, and revenue.</p>
          </div>
          <Link to="/instructor/courses/new" className="shrink-0">
            <Button variant="primary" className="flex items-center gap-2">
              <PlusCircle className="h-4 w-4" />
              Create New Course
            </Button>
          </Link>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Stats Grid */}
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
          {stats.map((stat, index) => (
            <div key={index} className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-lg ${stat.bg} ${stat.color}`}>
                <stat.icon className="h-6 w-6" />
              </div>
              <div>
                <p className="text-sm font-medium text-slate-500">{stat.label}</p>
                {loading ? (
                  <div className="mt-1 h-6 w-12 animate-pulse rounded bg-slate-200"></div>
                ) : (
                  <p className="text-2xl font-bold text-slate-900">{stat.value}</p>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Main Content Area */}
        <div className="space-y-6">
          <div className="flex items-center justify-between border-b border-slate-200 pb-4">
            <h2 className="text-xl font-bold text-slate-900">Your Recent Courses</h2>
            <Link to="/instructor/courses">
              <Button variant="outlined" className="!py-1.5 !px-3 text-xs">Manage All</Button>
            </Link>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {[1, 2, 3, 4].map(i => (
                <div key={i} className="h-64 animate-pulse rounded-xl bg-white shadow-sm border border-slate-100">
                  <div className="h-40 bg-slate-200 rounded-t-xl"></div>
                  <div className="p-4 space-y-3">
                    <div className="h-4 bg-slate-200 rounded w-3/4"></div>
                    <div className="h-3 bg-slate-200 rounded w-1/2"></div>
                    <div className="h-2 bg-slate-200 rounded w-full mt-4"></div>
                  </div>
                </div>
              ))}
            </div>
          ) : courses.length === 0 ? (
            <div className="flex flex-col items-center justify-center rounded-xl border border-slate-200 bg-white p-12 text-center shadow-sm">
              <BookOpen className="mb-4 h-12 w-12 text-slate-300" />
              <h3 className="mb-1 text-lg font-bold text-slate-900">No courses yet</h3>
              <p className="text-sm text-slate-500 mb-6">Create your first course to start teaching.</p>
              <Link to="/instructor/courses/new">
                <Button variant="primary">Create Course</Button>
              </Link>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {courses.map((course) => (
                <CourseCard
                  key={course.course_id}
                  title={course.title}
                  thumbnailUrl={course.thumbnail_url}
                  instructorName="You"
                  price={course.price ? Number(course.price) : undefined}
                  onClick={() => {
                    navigate(`/instructor/courses/${course.course_id}/edit`);
                  }}
                />
              ))}
            </div>
          )}
        </div>

      </div>
    </>
  );
};

export default InstructorDashboard;
