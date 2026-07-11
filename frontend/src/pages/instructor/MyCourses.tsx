// src/pages/instructor/MyCourses.tsx
import React, { useState, useMemo, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { useInstructorCourses } from '@/hooks/instructor/useInstructorCourses';
import { useSubmitCourse, useDeleteCourse } from '@/hooks/instructor/useCourse';
import Spinner from '@/components/common/Spinner';
import Card from '@/components/common/Card';
import StatusBadge from '@/components/common/StatusBadge';
import Pagination from '@/components/common/Pagination';
import Input from '@/components/common/Input';
import Select from '@/components/common/Select';
import ConfirmDialog from '@/components/common/ConfirmDialog';
import CourseCardMobile from '@/components/instructor/CourseCardMobile';
import Button from '@/components/ui/Button';
import { useToast } from '@/components/common/Toast';
import { PlusCircle, Search } from 'lucide-react';

const STATUS_OPTIONS = [
  { value: '', label: 'All Statuses' },
  { value: 'draft', label: 'Draft' },
  { value: 'pending_approval', label: 'Pending Approval' },
  { value: 'published', label: 'Published' },
  { value: 'changes_requested', label: 'Changes Requested' },
  { value: 'rejected', label: 'Rejected' },
  { value: 'pending_update', label: 'Pending Update' },
];

const MyCourses: React.FC = () => {
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState('');
  const [searchInput, setSearchInput] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);
  const { showToast } = useToast();

  // Debounce search
  const debounceRef = React.useRef<ReturnType<typeof setTimeout> | null>(null);
  const handleSearch = useCallback((val: string) => {
    setSearchInput(val);
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => { setDebouncedSearch(val); setPage(1); }, 400);
  }, []);

  const params = useMemo(() => ({
    page, limit: 10,
    ...(statusFilter && { status_filter: statusFilter }),
    ...(debouncedSearch && { search: debouncedSearch }),
  }), [page, statusFilter, debouncedSearch]);

  const { data, isLoading, isError, error } = useInstructorCourses(params);
  const submitMutation = useSubmitCourse();
  const deleteMutation = useDeleteCourse();

  const courses = data?.items || [];
  const totalPages = data?.pagination?.total_pages || 1;

  const handleSubmit = (id: string) => {
    submitMutation.mutate(id, {
      onSuccess: () => showToast('Course submitted for review'),
      onError: () => showToast('Failed to submit course', 'error'),
    });
  };

  const confirmDelete = () => {
    if (!deleteTarget) return;
    deleteMutation.mutate(deleteTarget, {
      onSuccess: () => { showToast('Course deleted'); setDeleteTarget(null); },
      onError: () => showToast('Failed to delete course', 'error'),
    });
  };

  return (
    <>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <h1 className="text-2xl font-bold text-slate-900">My Courses</h1>
          <Link to="/instructor/courses/new">
            <Button variant="primary" className="flex items-center gap-2">
              <PlusCircle className="h-4 w-4" /> New Course
            </Button>
          </Link>
        </div>

        {/* Filters */}
        <div className="flex flex-col gap-3 sm:flex-row w-full">
          <Input 
            containerClassName="flex-1"
            leftIcon={<Search className="h-4 w-4" />}
            placeholder="Search courses…" 
            value={searchInput} 
            onChange={(e) => handleSearch(e.target.value)} 
          />
          <Select options={STATUS_OPTIONS} value={statusFilter} onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }} className="sm:w-48" />
        </div>

        {/* Loading / Error */}
        {isLoading && <div className="py-16"><Spinner size="lg" label="Loading courses…" /></div>}
        {isError && <Card className="border-red-200 bg-red-50"><p className="text-sm text-red-600">{(error as any)?.response?.data?.detail || 'Failed to load courses.'}</p></Card>}

        {/* Content */}
        {!isLoading && !isError && (
          <>
            {courses.length === 0 ? (
              <Card className="py-12 text-center">
                <p className="text-slate-500">No courses found.</p>
              </Card>
            ) : (
              <>
                {/* Desktop table */}
                <div className="hidden md:block overflow-x-auto rounded-xl border border-slate-200 bg-white">
                  <table className="w-full text-sm">
                    <thead className="border-b border-slate-200 bg-slate-50">
                      <tr>
                        <th className="px-4 py-3 text-left font-medium text-slate-600">Title</th>
                        <th className="px-4 py-3 text-left font-medium text-slate-600">Status</th>
                        <th className="px-4 py-3 text-left font-medium text-slate-600">Price</th>
                        <th className="px-4 py-3 text-right font-medium text-slate-600">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {courses.map((c) => {
                        const canSubmit = c.course_status === 'draft' || c.course_status === 'rejected';
                        return (
                          <tr key={c.course_id} className="hover:bg-slate-50">
                            <td className="px-4 py-3 font-medium text-slate-900 max-w-xs truncate">{c.title}</td>
                            <td className="px-4 py-3"><StatusBadge status={c.course_status as any} /></td>
                            <td className="px-4 py-3 text-slate-600">{c.price ? `₹${Number(c.price).toFixed(2)}` : 'Free'}</td>
                            <td className="px-4 py-3 text-right space-x-2">
                              <Link to={`/instructor/courses/${c.course_id}/edit`}><Button variant="outlined" className="!py-1 !px-2.5 text-xs">Edit</Button></Link>
                              {canSubmit && <Button variant="primary" className="!py-1 !px-2.5 text-xs" onClick={() => handleSubmit(c.course_id)} disabled={submitMutation.isPending}>Submit</Button>}
                              <Button variant="outlined" className="!py-1 !px-2.5 text-xs !text-red-600 !border-red-300 hover:!bg-red-50" onClick={() => setDeleteTarget(c.course_id)}>Delete</Button>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>

                {/* Mobile cards */}
                <div className="space-y-3 md:hidden">
                  {courses.map((c) => (
                    <CourseCardMobile key={c.course_id} course={c} onSubmit={handleSubmit} onDelete={setDeleteTarget} submitLoading={submitMutation.isPending} />
                  ))}
                </div>

                <Pagination page={page} totalPages={totalPages} onPageChange={setPage} />
              </>
            )}
          </>
        )}
      </div>

      <ConfirmDialog
        isOpen={!!deleteTarget}
        onClose={() => setDeleteTarget(null)}
        onConfirm={confirmDelete}
        title="Delete Course"
        message="Are you sure you want to delete this course? This action cannot be undone."
        confirmLabel="Delete"
        variant="danger"
        loading={deleteMutation.isPending}
      />
    </>
  );
};

export default MyCourses;
