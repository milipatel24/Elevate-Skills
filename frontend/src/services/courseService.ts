import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

// Centralized service for public course-related API calls

let categoriesPromiseCache: Record<string, Promise<any>> = {};

export const courseService = {
  // GET /public/courses — paginated public catalog 
  getPublicCourses: (params: Record<string, string>) =>
    axiosInstance.get(ENDPOINTS.PUBLIC.COURSES, { params }),

  // GET /public/courses/:courseId — single course detail 
  getPublicCourseDetail: (courseId: string) =>
    axiosInstance.get(`${ENDPOINTS.PUBLIC.COURSES}/${courseId}`),

  // GET /public/courses/:courseId/curriculum — course curriculum 
  getPublicCourseCurriculum: (courseId: string) =>
    axiosInstance.get(`${ENDPOINTS.PUBLIC.COURSES}/${courseId}/curriculum`),

  // GET /public/instructors/:instructorId — instructor public profile 
  getPublicInstructor: (instructorId: string) =>
    axiosInstance.get(`${ENDPOINTS.PUBLIC.INSTRUCTORS}/${instructorId}`),

  // GET /categories — list categories 
  getCategories: (params?: Record<string, string>) => {
    const key = JSON.stringify(params || {});
    if (key in categoriesPromiseCache) {
      return categoriesPromiseCache[key];
    }
    const promise = axiosInstance.get(ENDPOINTS.PUBLIC.CATEGORIES, { params });
    categoriesPromiseCache[key] = promise;
    
    // Clear cache after 1 second so future page loads can refetch if needed
    promise.finally(() => {
      setTimeout(() => {
        delete categoriesPromiseCache[key];
      }, 1000);
    });
    
    return promise;
  },

  // GET /subcategories — list subcategories 
  getSubCategories: (params?: Record<string, string>) =>
    axiosInstance.get(ENDPOINTS.PUBLIC.SUBCATEGORIES, { params }),
};
