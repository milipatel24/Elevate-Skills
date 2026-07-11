import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import Button from '@/components/ui/Button';
import SearchInput from '@/components/ui/SearchInput';
import Pagination from '@/components/common/Pagination';
import { adminCoursesService } from '@/services/adminCoursesService';
import { BookOpen, Filter, Layers } from 'lucide-react';

interface Course {
  course_id: string;
  title: string;
  thumbnail_url: string | null;
  price: number | null;
  level: string | null;
  language: string | null;
  course_status: string;
  duration_minutes: number | null;
  category: { category_name: string } | null;
  sub_category: { sub_category_name: string } | null;
}

const AdminCourses: React.FC = () => {
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [totalPages, setTotalPages] = useState(1);
  const [searchInput, setSearchInput] = useState('');

  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const page = parseInt(searchParams.get('page') || '1', 10);
  const search = searchParams.get('search') || '';
  const status = searchParams.get('status') || '';

  useEffect(() => {
    setSearchInput(search);
  }, [search]);

  useEffect(() => {
    const fetchCourses = async () => {
      try {
        setLoading(true);
        setError('');
        
        const params: Record<string, any> = { page, limit: 10 };
        if (search) params.search = search;
        if (status) params.status = status;
        
        const categoryId = searchParams.get('category_id');
        if (categoryId) params.category_id = categoryId;

        const response = await adminCoursesService.getCourses(params);
        const data = response.data.data || response.data;
        
        setCourses(data.courses || []);
        setTotalPages(data.pagination?.total_pages || 1);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load courses.');
      } finally {
        setLoading(false);
      }
    };
    fetchCourses();
  }, [page, search, status, searchParams]);

  const updateParams = (updates: Record<string, string>) => {
    const newParams = new URLSearchParams(searchParams);
    Object.entries(updates).forEach(([key, value]) => {
      if (value) {
        newParams.set(key, value);
      } else {
        newParams.delete(key);
      }
    });
    
    if (!updates.page && updates.page !== '') {
        newParams.set('page', '1');
    }
    
    setSearchParams(newParams);
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateParams({ search: searchInput });
  };

  const getStatusBadge = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'published':
        return <span className="inline-flex rounded-full bg-green-100 px-2 py-1 text-xs font-semibold text-green-700">Published</span>;
      case 'draft':
        return <span className="inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700">Draft</span>;
      case 'pending_approval':
        return <span className="inline-flex rounded-full bg-amber-100 px-2 py-1 text-xs font-semibold text-amber-700">Pending Approval</span>;
      case 'changes_requested':
        return <span className="inline-flex rounded-full bg-orange-100 px-2 py-1 text-xs font-semibold text-orange-700">Changes Requested</span>;
      case 'rejected':
        return <span className="inline-flex rounded-full bg-red-100 px-2 py-1 text-xs font-semibold text-red-700">Rejected</span>;
      case 'pending_update':
        return <span className="inline-flex rounded-full bg-blue-100 px-2 py-1 text-xs font-semibold text-blue-700">Pending Update</span>;
      default:
        return <span className="inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700 capitalize">{status?.replace('_', ' ')}</span>;
    }
  };

  return (
    <>
      <div className="space-y-6 pb-10">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Manage Courses</h2>
            <p className="text-slate-500">Review and moderate all courses on the platform.</p>
          </div>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        {/* Filters and Search */}
        <div className="flex flex-col sm:flex-row gap-4 items-center justify-between bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <form onSubmit={handleSearchSubmit} className="w-full sm:w-80">
            <SearchInput 
              placeholder="Search courses..." 
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
            />
          </form>

          <div className="flex w-full sm:w-auto items-center gap-3">
            <div className="flex items-center gap-2">
              <Filter className="h-4 w-4 text-slate-400" />
              <select 
                value={status} 
                onChange={(e) => updateParams({ status: e.target.value })}
                className="h-10 rounded-lg border border-slate-200 bg-white px-3 text-sm text-slate-700 outline-none focus:border-blue-500"
              >
                <option value="">All Statuses</option>
                <option value="draft">Draft</option>
                <option value="pending_approval">Pending Approval</option>
                <option value="published">Published</option>
                <option value="changes_requested">Changes Requested</option>
                <option value="rejected">Rejected</option>
                <option value="pending_update">Pending Update</option>
              </select>
            </div>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden flex flex-col">
          <div className="flex items-center justify-between border-b border-slate-200 p-5 bg-slate-50">
            <div className="flex items-center gap-2 text-slate-800">
              <BookOpen className="h-5 w-5 text-purple-600" />
              <h3 className="text-lg font-bold">All Courses</h3>
            </div>
          </div>
          <div className="p-0 overflow-x-auto flex-1">
            <table className="w-full text-left text-sm text-slate-600">
              <thead className="bg-white text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="px-6 py-4 font-medium w-16">Image</th>
                  <th className="px-6 py-4 font-medium">Title & Category</th>
                  <th className="px-6 py-4 font-medium">Price</th>
                  <th className="px-6 py-4 font-medium">Status</th>
                  <th className="px-6 py-4 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 bg-white">
                {loading ? (
                  [1, 2, 3, 4, 5].map(i => (
                    <tr key={i}>
                      <td className="px-6 py-4"><div className="h-10 w-16 bg-slate-200 rounded animate-pulse"></div></td>
                      <td className="px-6 py-4">
                        <div className="h-4 bg-slate-200 rounded animate-pulse w-48 mb-2"></div>
                        <div className="h-3 bg-slate-200 rounded animate-pulse w-24"></div>
                      </td>
                      <td className="px-6 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-16"></div></td>
                      <td className="px-6 py-4"><div className="h-6 bg-slate-200 rounded-full animate-pulse w-20"></div></td>
                      <td className="px-6 py-4"><div className="h-8 bg-slate-200 rounded animate-pulse w-20 ml-auto"></div></td>
                    </tr>
                  ))
                ) : courses.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-6 py-12 text-center text-slate-500">No courses found matching your filters.</td>
                  </tr>
                ) : (
                  courses.map((course) => (
                    <tr key={course.course_id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-6 py-4">
                        <div className="h-10 w-16 bg-slate-100 rounded overflow-hidden flex items-center justify-center shrink-0">
                          {course.thumbnail_url ? (
                            <img src={course.thumbnail_url} alt="" className="h-full w-full object-cover" />
                          ) : (
                            <Layers className="h-4 w-4 text-slate-400" />
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <div className="font-medium text-slate-900 line-clamp-1" title={course.title}>
                          {course.title}
                        </div>
                        <div className="text-xs text-slate-500 mt-1 flex items-center gap-2">
                          {course.category?.category_name || 'No Category'}
                          {course.level && <span className="px-1.5 py-0.5 rounded bg-slate-100 text-[10px]">{course.level}</span>}
                          {course.language && <span className="px-1.5 py-0.5 rounded bg-slate-100 text-[10px]">{course.language}</span>}
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        {course.price && course.price > 0 ? `₹ ${course.price}` : 'Free'}
                      </td>
                      <td className="px-6 py-4">
                        {getStatusBadge(course.course_status)}
                      </td>
                      <td className="px-6 py-4 text-right">
                        <Button 
                          variant="outlined" 
                          className="!py-1.5 !px-3 text-xs"
                          onClick={() => navigate(`/admin/courses/${course.course_id}`)}
                        >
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

        {!loading && courses.length > 0 && (
          <Pagination 
            page={page} 
            totalPages={totalPages} 
            onPageChange={(newPage) => updateParams({ page: newPage.toString() })} 
          />
        )}
      </div>
    </>
  );
};

export default AdminCourses;
