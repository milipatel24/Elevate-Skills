// src/hooks/instructor/useCourseDocuments.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { fetchDocuments, uploadDocuments, deleteDocument, type CourseDocument } from '@/api/instructor';
import { useMemo } from 'react';

const docsKey = (courseId: string) => ['instructor', 'documents', courseId] as const;

export const useCourseDocuments = (courseId: string) => {
  const query = useQuery({
    queryKey: docsKey(courseId),
    queryFn: () => fetchDocuments(courseId),
    enabled: !!courseId,
  });

  const hasPending = useMemo(() => {
    const items: CourseDocument[] = query.data?.items || [];
    return items.some((d) => d.processing_status === 'pending' || d.processing_status === 'processing');
  }, [query.data]);

  return useQuery({
    queryKey: docsKey(courseId),
    queryFn: () => fetchDocuments(courseId),
    enabled: !!courseId,
    refetchInterval: hasPending ? 5000 : false,
  });
};

export const useUploadDocuments = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (files: File[]) => uploadDocuments(courseId, files),
    onSuccess: () => qc.invalidateQueries({ queryKey: docsKey(courseId) }),
  });
};

export const useDeleteDocument = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (documentId: string) => deleteDocument(courseId, documentId),
    onSuccess: () => qc.invalidateQueries({ queryKey: docsKey(courseId) }),
  });
};
