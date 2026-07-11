// src/hooks/instructor/useCourse.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchCourse, createCourse, updateCourse, deleteCourse, submitCourseForReview } from '@/api/instructor';
import { INSTRUCTOR_COURSES_KEY } from './useInstructorCourses';

export const useCourse = (id?: string) => {
  return useQuery({
    queryKey: ['instructor', 'course', id],
    queryFn: () => fetchCourse(id!),
    enabled: !!id,
  });
};

export const useCreateCourse = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: createCourse,
    onSuccess: () => qc.invalidateQueries({ queryKey: INSTRUCTOR_COURSES_KEY }),
  });
};

export const useUpdateCourse = (id: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (formData: FormData) => updateCourse(id, formData),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: INSTRUCTOR_COURSES_KEY });
      qc.invalidateQueries({ queryKey: ['instructor', 'course', id] });
    },
  });
};

export const useDeleteCourse = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: deleteCourse,
    onSuccess: () => qc.invalidateQueries({ queryKey: INSTRUCTOR_COURSES_KEY }),
  });
};

export const useSubmitCourse = () => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: submitCourseForReview,
    onSuccess: (_data, courseId) => {
      qc.invalidateQueries({ queryKey: INSTRUCTOR_COURSES_KEY });
      qc.invalidateQueries({ queryKey: ['instructor', 'course', courseId] });
    },
  });
};
