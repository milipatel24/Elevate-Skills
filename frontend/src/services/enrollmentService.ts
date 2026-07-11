import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

// Centralized service for all enrollment-related API calls

export const enrollmentService = {
  // GET /student/enrollments — list all enrolled courses
  getMyEnrollments: () =>
    axiosInstance.get(ENDPOINTS.STUDENT.ENROLLMENTS),

  // GET /student/enrollments/:id — single enrollment detail (sections → lessons with is_completed)
  getEnrollmentDetail: (enrollmentId: string) =>
    axiosInstance.get(`${ENDPOINTS.STUDENT.ENROLLMENTS}/${enrollmentId}`),

  // GET /student/courses/:courseId/enrollment-status — check if enrolled
  getEnrollmentStatus: (courseId: string) =>
    axiosInstance.get(`/api/v1/student/courses/${courseId}/enrollment-status`),

  // POST /student/courses/:courseId/enroll — enroll in a course
  enrollInCourse: (courseId: string) =>
    axiosInstance.post(`/api/v1/student/courses/${courseId}/enroll`),

  // GET /student/enrollments/:id/progress — overall progress + per-lesson status
  getProgress: (enrollmentId: string) =>
    axiosInstance.get(`${ENDPOINTS.STUDENT.ENROLLMENTS}/${enrollmentId}/progress`),

  // PATCH /student/enrollments/:enrollmentId/lessons/:lessonId/complete
  markLessonComplete: (enrollmentId: string, lessonId: string) =>
    axiosInstance.patch(
      `${ENDPOINTS.STUDENT.ENROLLMENTS}/${enrollmentId}/lessons/${lessonId}/complete`
    ),

  // PATCH /student/enrollments/:enrollmentId/lessons/:lessonId/incomplete
  markLessonIncomplete: (enrollmentId: string, lessonId: string) =>
    axiosInstance.patch(
      `${ENDPOINTS.STUDENT.ENROLLMENTS}/${enrollmentId}/lessons/${lessonId}/incomplete`
    ),
};
