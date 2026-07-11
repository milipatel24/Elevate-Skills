// src/hooks/instructor/useInstructorCourses.ts
import { useQuery } from '@tanstack/react-query';
import { fetchInstructorCourses, type CourseListParams } from '@/api/instructor';

export const INSTRUCTOR_COURSES_KEY = ['instructor', 'courses'] as const;

export const useInstructorCourses = (params?: CourseListParams) => {
  return useQuery({
    queryKey: [...INSTRUCTOR_COURSES_KEY, params],
    queryFn: () => fetchInstructorCourses(params),
  });
};
