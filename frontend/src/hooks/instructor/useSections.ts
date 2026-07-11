// src/hooks/instructor/useSections.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchSections, createSection, updateSection, deleteSection } from '@/api/instructor';

export const sectionsKey = (courseId: string) => ['instructor', 'sections', courseId] as const;

export const useSections = (courseId: string) => {
  return useQuery({
    queryKey: sectionsKey(courseId),
    queryFn: () => fetchSections(courseId),
    enabled: !!courseId,
  });
};

export const useCreateSection = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: { title: string; description?: string }) => createSection(courseId, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: sectionsKey(courseId) }),
  });
};

export const useUpdateSection = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ sectionId, ...body }: { sectionId: string; title: string; description?: string }) =>
      updateSection(courseId, sectionId, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: sectionsKey(courseId) }),
  });
};

export const useDeleteSection = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (sectionId: string) => deleteSection(courseId, sectionId),
    onSuccess: () => qc.invalidateQueries({ queryKey: sectionsKey(courseId) }),
  });
};
