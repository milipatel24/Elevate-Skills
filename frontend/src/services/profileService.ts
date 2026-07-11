import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

// Centralized service for student profile API calls

export const profileService = {
  // GET /student/profile
  getStudentProfile: () =>
    axiosInstance.get(ENDPOINTS.STUDENT.PROFILE),

  // PATCH /student/profile
  updateStudentProfile: (data: {
    education_level?: string;
    learning_goal?: string;
    preferred_language?: string;
    bio?: string;
  }) =>
    axiosInstance.patch(ENDPOINTS.STUDENT.PROFILE, data),
};
