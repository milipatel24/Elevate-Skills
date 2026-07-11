import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

export const adminCoursesService = {
  getCourses: (params?: Record<string, any>) =>
    axiosInstance.get(ENDPOINTS.ADMIN.COURSES, { params }),
    
  getCourseDetail: (courseId: string) =>
    axiosInstance.get(`${ENDPOINTS.ADMIN.COURSES}/${courseId}`),
    
  approveCourse: (courseId: string) =>
    axiosInstance.patch(`${ENDPOINTS.ADMIN.COURSES}/${courseId}/approve`),
    
  rejectCourse: (courseId: string, reason: string) =>
    axiosInstance.patch(`${ENDPOINTS.ADMIN.COURSES}/${courseId}/reject`, { reason }),
    
  requestChanges: (courseId: string, feedback: string) =>
    axiosInstance.patch(`${ENDPOINTS.ADMIN.COURSES}/${courseId}/request-changes`, { feedback }),
};
