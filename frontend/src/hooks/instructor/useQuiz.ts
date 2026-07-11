// src/hooks/instructor/useQuiz.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  fetchQuiz, createQuiz, updateQuiz, deleteQuiz, updateQuizStatus,
  fetchQuizQuestions, createQuizQuestion, updateQuizQuestion, deleteQuizQuestion,
} from '@/api/instructor';

const quizKey = (courseId: string) => ['instructor', 'quiz', courseId] as const;
const questionsKey = (courseId: string) => ['instructor', 'quiz-questions', courseId] as const;

export const useQuiz = (courseId: string) =>
  useQuery({ queryKey: quizKey(courseId), queryFn: () => fetchQuiz(courseId), retry: false });

export const useCreateQuiz = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (body: any) => createQuiz(courseId, body), onSuccess: () => qc.invalidateQueries({ queryKey: quizKey(courseId) }) });
};
export const useUpdateQuiz = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (body: any) => updateQuiz(courseId, body), onSuccess: () => qc.invalidateQueries({ queryKey: quizKey(courseId) }) });
};
export const useDeleteQuiz = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: () => deleteQuiz(courseId), onSuccess: () => qc.invalidateQueries({ queryKey: quizKey(courseId) }) });
};
export const useToggleQuizStatus = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (status: 'draft' | 'published') => updateQuizStatus(courseId, status), onSuccess: () => qc.invalidateQueries({ queryKey: quizKey(courseId) }) });
};

export const useQuizQuestions = (courseId: string) =>
  useQuery({ queryKey: questionsKey(courseId), queryFn: () => fetchQuizQuestions(courseId), enabled: !!courseId });

export const useCreateQuestion = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (body: any) => createQuizQuestion(courseId, body), onSuccess: () => { qc.invalidateQueries({ queryKey: questionsKey(courseId) }); qc.invalidateQueries({ queryKey: quizKey(courseId) }); } });
};
export const useUpdateQuestion = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: ({ questionId, ...body }: any) => updateQuizQuestion(courseId, questionId, body), onSuccess: () => { qc.invalidateQueries({ queryKey: questionsKey(courseId) }); qc.invalidateQueries({ queryKey: quizKey(courseId) }); } });
};
export const useDeleteQuestion = (courseId: string) => {
  const qc = useQueryClient();
  return useMutation({ mutationFn: (questionId: string) => deleteQuizQuestion(courseId, questionId), onSuccess: () => { qc.invalidateQueries({ queryKey: questionsKey(courseId) }); qc.invalidateQueries({ queryKey: quizKey(courseId) }); } });
};
