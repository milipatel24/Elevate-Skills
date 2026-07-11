// src/components/instructor/CourseCardMobile.tsx
import React from 'react';
import { Link } from 'react-router-dom';
import StatusBadge from '@/components/common/StatusBadge';
import Button from '@/components/ui/Button';
import type { InstructorCourse } from '@/api/instructor';

interface Props {
  course: InstructorCourse;
  onSubmit: (id: string) => void;
  onDelete: (id: string) => void;
  submitLoading: boolean;
}

const CourseCardMobile: React.FC<Props> = ({ course, onSubmit, onDelete, submitLoading }) => {
  const canSubmit = course.course_status === 'draft' || course.course_status === 'rejected';

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-sm font-semibold text-slate-900 line-clamp-2">{course.title}</h3>
        <StatusBadge status={course.course_status as any} />
      </div>
      {course.category_id && (
        <p className="text-xs text-slate-500">{course.language || '—'} · {course.level || '—'}</p>
      )}
      <p className="text-sm font-medium text-slate-700">
        {course.price ? `₹${Number(course.price).toFixed(2)}` : 'Free'}
      </p>
      <div className="flex flex-wrap gap-2 pt-1">
        <Link to={`/instructor/courses/${course.course_id}/edit`}>
          <Button variant="outlined" className="!py-1.5 !px-3 text-xs">Edit</Button>
        </Link>
        {canSubmit && (
          <Button variant="primary" className="!py-1.5 !px-3 text-xs" onClick={() => onSubmit(course.course_id)} disabled={submitLoading}>
            Submit
          </Button>
        )}
        <Button variant="outlined" className="!py-1.5 !px-3 text-xs !text-red-600 !border-red-300 hover:!bg-red-50" onClick={() => onDelete(course.course_id)}>
          Delete
        </Button>
      </div>
    </div>
  );
};

export default CourseCardMobile;
