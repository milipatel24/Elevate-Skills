import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

// Centralized service for student quiz API calls

const quizBase = (enrollmentId: string) =>
  `${ENDPOINTS.STUDENT.ENROLLMENTS}/${enrollmentId}/quiz`;

export const quizService = {
  // GET /student/enrollments/:id/quiz — fetch quiz + questions 
  getQuiz: (enrollmentId: string) =>
    axiosInstance.get(quizBase(enrollmentId)),

  // POST /student/enrollments/:id/quiz/attempts — start a new attempt 
  startAttempt: (enrollmentId: string) =>
    axiosInstance.post(`${quizBase(enrollmentId)}/attempts`),

  // POST /student/enrollments/:id/quiz/attempts/:attemptId/submit — submit answers 
  submitAttempt: (
    enrollmentId: string,
    attemptId: string,
    answers: { question_id: string; given_answer: boolean }[]
  ) =>
    axiosInstance.post(
      `${quizBase(enrollmentId)}/attempts/${attemptId}/submit`,
      { answers }
    ),

  // GET /student/enrollments/:id/quiz/attempts — list all attempts 
  getAttempts: (enrollmentId: string) =>
    axiosInstance.get(`${quizBase(enrollmentId)}/attempts`),

  // GET /student/enrollments/:id/quiz/attempts/:attemptId — single attempt result 
  getAttemptResult: (enrollmentId: string, attemptId: string) =>
    axiosInstance.get(`${quizBase(enrollmentId)}/attempts/${attemptId}`),
};
