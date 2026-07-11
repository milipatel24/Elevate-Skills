import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

export const adminUsersService = {
  getUsers: (params?: Record<string, any>) =>
    axiosInstance.get(ENDPOINTS.ADMIN.USERS, { params }),
  
  getUserDetail: (userId: string) =>
    axiosInstance.get(`${ENDPOINTS.ADMIN.USERS}/${userId}`),
    
  toggleStatus: (userId: string) =>
    axiosInstance.patch(`${ENDPOINTS.ADMIN.USERS}/${userId}/toggle-status`),
    
  deleteUser: (userId: string) =>
    axiosInstance.delete(`${ENDPOINTS.ADMIN.USERS}/${userId}`),
};
