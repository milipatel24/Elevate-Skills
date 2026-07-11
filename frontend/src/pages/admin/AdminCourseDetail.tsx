import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import Button from '@/components/ui/Button';
import { adminCoursesService } from '@/services/adminCoursesService';
import { ArrowLeft } from 'lucide-react';

// Subcomponents
import CourseSummaryCard from '@/components/admin/course-review/CourseSummaryCard';
import CourseStatusBar from '@/components/admin/course-review/CourseStatusBar';
import InstructorCard from '@/components/admin/course-review/InstructorCard';
import CurriculumAccordion from '@/components/admin/course-review/CurriculumAccordion';
import QuizSummaryCard from '@/components/admin/course-review/QuizSummaryCard';
import ReviewActionBar from '@/components/admin/course-review/ReviewActionBar';

export interface CourseDetail {
  course_id: string;
  title: string;
  description: string | null;
  short_description: string | null;
  thumbnail_url: string | null;
  price: number | null;
  discount_percentage: number | null;
  level: string | null;
  language: string | null;
  duration_minutes: number | null;
  course_status: string;
  published_at: string | null;
  approved_at: string | null;
  category: { category_name: string } | null;
  sub_category: { sub_category_name: string } | null;
  instructor: { instructor_profile_id: string; full_name: string; email: string; expertise: string | null } | null;
  sections: any[];
  quiz: { quiz_id: string; title: string; total_marks: number; passing_marks: number; time_limit_minutes: number } | null;
}

const AdminCourseDetail: React.FC = () => {
  const { courseId } = useParams<{ courseId: string }>();
  const navigate = useNavigate();

  const { data: course, isLoading: loading, error: queryError } = useQuery({
    queryKey: ['adminCourseDetail', courseId],
    queryFn: async () => {
      if (!courseId) throw new Error('No course ID provided');
      const response = await adminCoursesService.getCourseDetail(courseId);
      return (response.data.data || response.data) as CourseDetail;
    },
    enabled: !!courseId
  });

  const error = queryError ? (queryError as any).response?.data?.detail || 'Failed to load course details.' : '';

  if (loading) {
    return (
      
        <div className="flex justify-center items-center h-64">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent"></div>
        </div>
      
    );
  }

  if (!course && !loading) {
    return (
      
        <div className="flex flex-col items-center justify-center h-64 gap-4">
          <p className="text-slate-500">Course not found.</p>
          <Button onClick={() => navigate('/admin/courses')}>Back to Courses</Button>
        </div>
      
    );
  }

  return (
    
      <div className="space-y-6 pb-10">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-2">
          <div className="flex items-center gap-4">
            <button 
              onClick={() => navigate('/admin/courses')}
              className="flex items-center justify-center h-10 w-10 shrink-0 rounded-full border border-slate-200 bg-white text-slate-500 hover:bg-slate-50 transition"
            >
              <ArrowLeft className="h-5 w-5" />
            </button>
            <div>
              <h2 className="text-2xl font-bold text-slate-900">Course Review</h2>
              <p className="text-slate-500">Review content and moderate course.</p>
            </div>
          </div>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
          
          {/* Main Course Info (Left 2 Columns) */}
          <div className="lg:col-span-2 space-y-6">
            <CourseSummaryCard course={course!} />
            <CurriculumAccordion sections={course?.sections || []} />
            <QuizSummaryCard quiz={course?.quiz || null} />
          </div>

          {/* Sidebar (Right 1 Column) */}
          <div className="lg:col-span-1 space-y-6">
            <ReviewActionBar courseId={courseId!} status={course?.course_status || ''} />
            
            {course?.course_status !== 'pending_approval' && (
              <CourseStatusBar 
                status={course?.course_status || ''} 
                publishedAt={course?.published_at} 
                approvedAt={course?.approved_at} 
              />
            )}
            
            <InstructorCard instructor={course?.instructor || null} />
            
            {/* Pricing Card (Refactored inline since it's very tiny, or can stay here) */}
            <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
              <div className="border-b border-slate-200 p-4 bg-slate-50">
                <h4 className="font-bold text-slate-800">Pricing</h4>
              </div>
              <div className="p-4">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-sm text-slate-500">Regular Price</span>
                  <span className="font-bold text-slate-800">
                    {course?.price && course.price > 0 ? `₹ ${course.price}` : 'Free'}
                  </span>
                </div>
                {course?.discount_percentage && course.discount_percentage > 0 ? (
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-slate-500">Discount</span>
                    <span className="font-bold text-green-600">{course.discount_percentage}% OFF</span>
                  </div>
                ) : null}
              </div>
            </div>
            
          </div>
        </div>
      </div>
    
  );
};

export default AdminCourseDetail;
