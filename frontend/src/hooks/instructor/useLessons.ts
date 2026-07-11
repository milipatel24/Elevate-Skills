// src/hooks/instructor/useLessons.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchLessons, createLesson, updateLesson, deleteLesson, reorderLessons } from '@/api/instructor';

export const lessonsKey = (courseId: string, sectionId: string) =>
  ['instructor', 'lessons', courseId, sectionId] as const;

export const useLessons = (courseId: string, sectionId: string) => {
  return useQuery({
    queryKey: lessonsKey(courseId, sectionId),
    queryFn: () => fetchLessons(courseId, sectionId),
    enabled: !!courseId && !!sectionId,
  });
};

export const useCreateLesson = (courseId: string, sectionId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: { title: string; is_preview?: boolean }) => createLesson(courseId, sectionId, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: lessonsKey(courseId, sectionId) }),
  });
};

export const useUpdateLesson = (courseId: string, sectionId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ lessonId, ...body }: { lessonId: string; title?: string; is_preview?: boolean }) =>
      updateLesson(courseId, sectionId, lessonId, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: lessonsKey(courseId, sectionId) }),
  });
};

export const useDeleteLesson = (courseId: string, sectionId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (lessonId: string) => deleteLesson(courseId, sectionId, lessonId),
    onSuccess: () => qc.invalidateQueries({ queryKey: lessonsKey(courseId, sectionId) }),
  });
};

export const useReorderLessons = (courseId: string, sectionId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (order: { lesson_id: string; sort_order: number }[]) => reorderLessons(courseId, sectionId, order),
    onSuccess: () => qc.invalidateQueries({ queryKey: lessonsKey(courseId, sectionId) }),
  });
};
