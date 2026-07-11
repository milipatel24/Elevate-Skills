// src/hooks/instructor/useLessonContent.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  fetchLessonVideo, createLessonVideo, updateLessonVideo, deleteLessonVideo,
  fetchLessonArticle, createLessonArticle, updateLessonArticle, deleteLessonArticle,
} from '@/api/instructor';

const videoKey = (lessonId: string) => ['instructor', 'lesson-video', lessonId] as const;
const articleKey = (lessonId: string) => ['instructor', 'lesson-article', lessonId] as const;

export const useLessonVideo = (lessonId: string) =>
  useQuery({ queryKey: videoKey(lessonId), queryFn: () => fetchLessonVideo(lessonId), retry: false });

export const useLessonArticle = (lessonId: string) =>
  useQuery({ queryKey: articleKey(lessonId), queryFn: () => fetchLessonArticle(lessonId), retry: false });

export const useCreateVideo = (lessonId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (formData: FormData) => createLessonVideo(lessonId, formData), onSuccess: () => { qc.invalidateQueries({ queryKey: videoKey(lessonId) }); qc.invalidateQueries({ queryKey: ['instructor', 'lessons'] }); } });
};
export const useUpdateVideo = (lessonId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (body: any) => updateLessonVideo(lessonId, body), onSuccess: () => { qc.invalidateQueries({ queryKey: videoKey(lessonId) }); qc.invalidateQueries({ queryKey: ['instructor', 'lessons'] }); } });
};
export const useDeleteVideo = (lessonId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: () => deleteLessonVideo(lessonId), onSuccess: () => { qc.invalidateQueries({ queryKey: videoKey(lessonId) }); qc.invalidateQueries({ queryKey: ['instructor', 'lessons'] }); } });
};

export const useCreateArticle = (lessonId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (body: { content: string }) => createLessonArticle(lessonId, body), onSuccess: () => { qc.invalidateQueries({ queryKey: articleKey(lessonId) }); qc.invalidateQueries({ queryKey: ['instructor', 'lessons'] }); } });
};
export const useUpdateArticle = (lessonId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (body: { content?: string }) => updateLessonArticle(lessonId, body), onSuccess: () => { qc.invalidateQueries({ queryKey: articleKey(lessonId) }); qc.invalidateQueries({ queryKey: ['instructor', 'lessons'] }); } });
};
export const useDeleteArticle = (lessonId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: () => deleteLessonArticle(lessonId), onSuccess: () => { qc.invalidateQueries({ queryKey: articleKey(lessonId) }); qc.invalidateQueries({ queryKey: ['instructor', 'lessons'] }); } });
};
