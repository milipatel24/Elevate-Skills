import axiosInstance from '@/api/axios';

export const categoryService = {
  getCategories: (params: { page?: number; limit?: number; search?: string } = {}) => {
    return axiosInstance.get('/api/v1/categories', { params });
  },

  createCategory: (data: { category_name: string; description?: string }) => {
    return axiosInstance.post('/api/v1/categories', data);
  },

  updateCategory: (categoryId: string, data: { category_name?: string; description?: string }) => {
    return axiosInstance.put(`/api/v1/categories/${categoryId}`, data);
  },

  toggleStatus: (categoryId: string, status: 'active' | 'inactive') => {
    return axiosInstance.patch(`/api/v1/categories/${categoryId}/status`, { status });
  },

  deleteCategory: (categoryId: string) => {
    return axiosInstance.delete(`/api/v1/categories/${categoryId}`);
  }
};
