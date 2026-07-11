// src/pages/instructor/CourseForm.tsx
import React, { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { useNavigate } from 'react-router-dom';
import Input from '@/components/common/Input';
import Select from '@/components/common/Select';
import FileUpload from '@/components/common/FileUpload';
import StatusBadge from '@/components/common/StatusBadge';
import Button from '@/components/ui/Button';
import Spinner from '@/components/common/Spinner';
import Card from '@/components/common/Card';
import { useToast } from '@/components/common/Toast';
import { useCategories, useSubcategories } from '@/hooks/instructor/useCategories';
import { useCourse, useCreateCourse, useUpdateCourse, useSubmitCourse } from '@/hooks/instructor/useCourse';
import { AlertTriangle } from 'lucide-react';

interface CourseFormValues {
  title: string;
  description: string;
  short_description: string;
  category_id: string;
  sub_category_id: string;
  suggested_category: string;
  suggested_subcategory: string;
  level: string;
  language: string;
  price: string;
  discount_percentage: string;
}

const LEVEL_OPTIONS = [
  { value: '', label: 'Select level' },
  { value: 'beginner', label: 'Beginner' },
  { value: 'intermediate', label: 'Intermediate' },
  { value: 'advanced', label: 'Advanced' },
];

interface Props {
  courseId?: string;
}

const CourseForm: React.FC<Props> = ({ courseId }) => {
  const isEdit = !!courseId;
  const navigate = useNavigate();
  const { showToast } = useToast();
  const { register, handleSubmit, reset, watch, formState: { errors } } = useForm<CourseFormValues>();
  const [thumbnail, setThumbnail] = useState<File[]>([]);
  const [documents, setDocuments] = useState<File[]>([]);

  const { data: course, isLoading: courseLoading } = useCourse(courseId);
  const { data: categories } = useCategories();
  const watchCategoryId = watch('category_id');
  const { data: subcategories } = useSubcategories(watchCategoryId);

  const createMutation = useCreateCourse();
  const updateMutation = useUpdateCourse(courseId || '');
  const submitMutation = useSubmitCourse();

  useEffect(() => {
    if (course) {
      reset({
        title: course.title || '',
        description: course.description || '',
        short_description: course.short_description || '',
        category_id: course.category_id || '',
        sub_category_id: course.sub_category_id || '',
        suggested_category: course.suggested_category || '',
        suggested_subcategory: course.suggested_subcategory || '',
        level: course.level || '',
        language: course.language || '',
        price: course.price?.toString() || '',
        discount_percentage: course.discount_percentage?.toString() || '',
      });
    }
  }, [course, reset]);

  const categoryOptions = (Array.isArray(categories) ? categories : categories?.items || []).map((c: any) => ({ value: c.category_id, label: c.category_name }));
  const subcategoryOptions = (Array.isArray(subcategories) ? subcategories : subcategories?.items || []).map((s: any) => ({ value: s.sub_category_id, label: s.sub_category_name }));

  const onSubmit = (values: CourseFormValues) => {
    const fd = new FormData();
    if (values.title) fd.append('title', values.title);
    if (values.description !== undefined) fd.append('description', values.description);
    if (values.short_description !== undefined) fd.append('short_description', values.short_description);
    if (values.category_id) fd.append('category_id', values.category_id);
    if (values.sub_category_id) fd.append('sub_category_id', values.sub_category_id);
    if (values.suggested_category) fd.append('suggested_category', values.suggested_category);
    if (values.suggested_subcategory) fd.append('suggested_subcategory', values.suggested_subcategory);
    if (values.level) fd.append('level', values.level);
    if (values.language) fd.append('language', values.language);
    if (values.price !== undefined && values.price !== '') fd.append('price', values.price);
    if (values.discount_percentage !== undefined && values.discount_percentage !== '') fd.append('discount_percentage', values.discount_percentage);
    if (thumbnail[0]) fd.append('thumbnail', thumbnail[0]);
    documents.forEach((f) => fd.append('documents', f));

    const mutation = isEdit ? updateMutation : createMutation;
    mutation.mutate(fd, {
      onSuccess: (data: any) => {
        showToast(isEdit ? 'Course updated' : 'Course created');
        if (!isEdit) navigate(`/instructor/courses/${data.course_id}/edit`);
      },
      onError: () => showToast('Failed to save course', 'error'),
    });
  };

  if (isEdit && courseLoading) return <><div className="py-16"><Spinner size="lg" label="Loading course…" /></div></>;

  const status = course?.course_status;
  const showFeedbackAlert = status === 'rejected' || status === 'changes_requested';

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      {/* Status badge */}
      {status && (
        <div className="flex items-center gap-3">
          <span className="text-sm font-medium text-slate-500">Status:</span>
          <StatusBadge status={status as any} />
        </div>
      )}

      {/* Rejection / changes-requested feedback */}
      {showFeedbackAlert && (
        <Card className="!border-orange-300 !bg-orange-50">
          <div className="flex items-start gap-3">
            <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-orange-600" />
            <div>
              <p className="text-sm font-semibold text-orange-800">Admin Feedback</p>
              <p className="text-sm text-orange-700">
                This course has been {status === 'rejected' ? 'rejected' : 'sent back for changes'}. Please review the feedback and update accordingly.
              </p>
              <div className="mt-2 text-sm text-orange-900 font-medium whitespace-pre-wrap">
                {status === 'rejected' ? course?.rejection_reason : course?.admin_feedback}
              </div>
            </div>
          </div>
        </Card>
      )}

      {/* Basic info */}
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="sm:col-span-2">
          <Input label="Title *" {...register('title', { required: 'Title is required' })} error={errors.title?.message} />
        </div>
        <div className="sm:col-span-2">
          <label className="mb-1.5 block text-sm font-medium text-slate-700">Description</label>
          <textarea {...register('description')} rows={4} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
        </div>
        <div className="sm:col-span-2">
          <Input label="Short Description" {...register('short_description')} />
        </div>
      </div>

      {/* Category */}
      <div className="grid gap-4 sm:grid-cols-2">
        <Select label="Category" options={categoryOptions} placeholder="Select category" {...register('category_id')} />
        <Select label="Subcategory" options={subcategoryOptions} placeholder="Select subcategory" {...register('sub_category_id')} disabled={!watchCategoryId} />
        {!watchCategoryId && (
          <>
            <Input label="Suggested Category" {...register('suggested_category')} />
            <Input label="Suggested Subcategory" {...register('suggested_subcategory')} />
          </>
        )}
      </div>

      {/* Details */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Select label="Level" options={LEVEL_OPTIONS} {...register('level')} />
        <Input label="Language" {...register('language')} placeholder="e.g. English" />
        <Input label="Price (₹)" type="number" step="0.01" min="0" {...register('price')} />
        <Input label="Discount %" type="number" min="0" max="100" {...register('discount_percentage')} />
      </div>

      {/* Media */}
      <div className="grid gap-4 sm:grid-cols-2">
        <FileUpload label="Thumbnail (image)" accept="image/*" value={thumbnail} onChange={setThumbnail} maxSizeMB={5} />
        <FileUpload label="Documents (PDF)" accept=".pdf" multiple value={documents} onChange={setDocuments} maxSizeMB={10} />
      </div>

      {course?.thumbnail_url && thumbnail.length === 0 && (
        <p className="text-xs text-slate-500">Current thumbnail: {course.thumbnail_url.split('/').pop()}</p>
      )}

      {/* Submit */}
      <div className="flex justify-end gap-3 pt-4 border-t border-slate-200">
        <Button variant="outlined" type="button" onClick={() => navigate(-1)}>Cancel</Button>
        {isEdit && (status === 'draft' || status === 'rejected' || status === 'changes_requested') && (
          <Button 
            variant="outlined" 
            type="button" 
            className="border-blue-200 bg-blue-50 text-blue-700 hover:bg-blue-100"
            disabled={submitMutation.isPending}
            onClick={() => {
              if (courseId) {
                submitMutation.mutate(courseId, {
                  onSuccess: () => showToast('Course submitted for review successfully!'),
                  onError: () => showToast('Failed to submit course', 'error'),
                });
              }
            }}
          >
            {submitMutation.isPending ? 'Submitting…' : 'Submit for Review'}
          </Button>
        )}
        <Button variant="primary" type="submit" disabled={createMutation.isPending || updateMutation.isPending}>
          {(createMutation.isPending || updateMutation.isPending) ? 'Saving…' : isEdit ? 'Update Course' : 'Create Course'}
        </Button>
      </div>
    </form>
  );
};

export default CourseForm;
