import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Users, GraduationCap, Presentation, BookOpen, Clock, CheckCircle, Layers } from 'lucide-react';
import Button from '@/components/ui/Button';
import { adminUsersService } from '@/services/adminUsersService';
import { adminCoursesService } from '@/services/adminCoursesService';

interface Course {
  course_id: string;
  title: string;
  thumbnail_url: string | null;
  category?: { category_name: string };
}

interface DashboardStats {
  totalUsers: number;
  totalStudents: number;
  totalInstructors: number;
  totalCourses: number;
  coursesPending: number;
  publishedCourses: number;
}

const AdminDashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats>({
    totalUsers: 0,
    totalStudents: 0,
    totalInstructors: 0,
    totalCourses: 0,
    coursesPending: 0,
    publishedCourses: 0,
  });
  
  const [pendingCourses, setPendingCourses] = useState<Course[]>([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const navigate = useNavigate();

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true);
        setError('');

        const [
          usersRes,
          studentsRes,
          instructorsRes,
          coursesRes,
          pendingCoursesRes,
          publishedCoursesRes
        ] = await Promise.all([
          adminUsersService.getUsers({ page: 1, limit: 1 }),
          adminUsersService.getUsers({ role: 'student', page: 1, limit: 1 }),
          adminUsersService.getUsers({ role: 'instructor', page: 1, limit: 1 }),
          adminCoursesService.getCourses({ page: 1, limit: 1 }),
          adminCoursesService.getCourses({ status: 'pending_approval', page: 1, limit: 5 }),
          adminCoursesService.getCourses({ status: 'published', page: 1, limit: 1 })
        ]);

        const extractTotal = (res: any) => {
          const data = res.data.data || res.data;
          return data.pagination?.total_records || 0;
        };

        setStats({
          totalUsers: extractTotal(usersRes),
          totalStudents: extractTotal(studentsRes),
          totalInstructors: extractTotal(instructorsRes),
          totalCourses: extractTotal(coursesRes),
          coursesPending: extractTotal(pendingCoursesRes),
          publishedCourses: extractTotal(publishedCoursesRes)
        });

        const pendingData = pendingCoursesRes.data.data || pendingCoursesRes.data;
        setPendingCourses(pendingData.courses || []);

      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load dashboard statistics.');
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  const statCards = [
    {
      label: 'Total Users',
      value: stats.totalUsers,
      icon: Users,
      color: 'text-blue-600',
      bg: 'bg-blue-100',
      onClick: () => navigate('/admin/users'),
      clickable: true
    },
    {
      label: 'Total Students',
      value: stats.totalStudents,
      icon: GraduationCap,
      color: 'text-indigo-600',
      bg: 'bg-indigo-100',
      onClick: () => navigate('/admin/users?role=student'),
      clickable: true
    },
    {
      label: 'Total Instructors',
      value: stats.totalInstructors,
      icon: Presentation,
      color: 'text-purple-600',
      bg: 'bg-purple-100',
      onClick: () => navigate('/admin/users?role=instructor'),
      clickable: true
    },
    {
      label: 'Total Courses',
      value: stats.totalCourses,
      icon: BookOpen,
      color: 'text-teal-600',
      bg: 'bg-teal-100',
      onClick: () => navigate('/admin/courses'),
      clickable: true
    },
    {
      label: 'Courses Pending Approval',
      value: stats.coursesPending,
      icon: Clock,
      color: 'text-amber-600',
      bg: 'bg-amber-100',
      onClick: () => navigate('/admin/courses?status=pending_approval'),
      clickable: true
    },
    {
      label: 'Published Courses',
      value: stats.publishedCourses,
      icon: CheckCircle,
      color: 'text-emerald-600',
      bg: 'bg-emerald-100',
      onClick: () => navigate('/admin/courses?status=published'),
      clickable: true
    }
  ];

  return (
    <>
      <div className="space-y-8 pb-10 mx-auto">

        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Admin Dashboard</h2>
            <p className="text-slate-500">Platform overview and moderation.</p>
          </div>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Stats Grid */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {statCards.map((stat, index) => (
            <div
              key={index}
              onClick={stat.onClick}
              className={`flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all ${stat.clickable ? 'cursor-pointer hover:shadow-md hover:border-amber-200' : 'hover:shadow-md'}`}
            >
              <div className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-lg ${stat.bg} ${stat.color}`}>
                <stat.icon className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">{stat.label}</p>
                {loading ? (
                  <div className="mt-1 h-8 w-16 animate-pulse rounded bg-slate-200"></div>
                ) : (
                  <p className="text-2xl font-bold text-slate-900">{stat.value}</p>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Pending Approval Queue */}
        <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden flex flex-col mt-8">
          <div className="flex items-center justify-between border-b border-slate-200 p-5">
            <h3 className="text-lg font-bold text-slate-900">Pending Approval Queue</h3>
            <Button variant="outlined" className="!py-1.5 !px-3 text-xs" onClick={() => navigate('/admin/courses?status=pending_approval')}>
              View All
            </Button>
          </div>
          <div className="p-0 overflow-x-auto flex-1">
            <table className="w-full text-left text-sm text-slate-600">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="px-5 py-3 font-medium w-16">Image</th>
                  <th className="px-5 py-3 font-medium">Title</th>
                  <th className="px-5 py-3 font-medium">Category</th>
                  <th className="px-5 py-3 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  [1, 2, 3].map(i => (
                    <tr key={i}>
                      <td className="px-5 py-4"><div className="h-10 w-16 bg-slate-200 rounded animate-pulse"></div></td>
                      <td className="px-5 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-3/4"></div></td>
                      <td className="px-5 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-1/2"></div></td>
                      <td className="px-5 py-4"><div className="h-8 bg-slate-200 rounded animate-pulse w-16 ml-auto"></div></td>
                    </tr>
                  ))
                ) : pendingCourses.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-5 py-8 text-center text-slate-500">No courses waiting for review.</td>
                  </tr>
                ) : (
                  pendingCourses.map((course) => (
                    <tr key={course.course_id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-5 py-3">
                        <div className="h-10 w-16 bg-slate-100 rounded overflow-hidden flex items-center justify-center shrink-0">
                          {course.thumbnail_url ? (
                            <img src={course.thumbnail_url} alt="" className="h-full w-full object-cover" />
                          ) : (
                            <Layers className="h-4 w-4 text-slate-400" />
                          )}
                        </div>
                      </td>
                      <td className="px-5 py-3">
                        <div className="font-medium text-slate-900 line-clamp-1" title={course.title}>
                          {course.title}
                        </div>
                      </td>
                      <td className="px-5 py-3 text-slate-500">
                        {course.category?.category_name || '-'}
                      </td>
                      <td className="px-5 py-3 text-right">
                        <Button variant="outlined" className="!py-1 !px-2 text-xs" onClick={() => navigate(`/admin/courses/${course.course_id}`)}>
                          Review
                        </Button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

      </div>
    </>
  );
};

export default AdminDashboard;
