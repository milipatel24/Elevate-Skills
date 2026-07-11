import axiosInstance from '@/api/axios';

export const subcategoryService = {
  getSubcategories: (params: { page?: number; limit?: number; search?: string; category_id?: string } = {}) => {
    return axiosInstance.get('/api/v1/subcategories', { params });
  },

  createSubcategory: (data: { category_id: string; sub_category_name: string; description?: string }) => {
    return axiosInstance.post('/api/v1/subcategories', data);
  },

  updateSubcategory: (subcategoryId: string, data: { category_id?: string; sub_category_name?: string; description?: string }) => {
    return axiosInstance.put(`/api/v1/subcategories/${subcategoryId}`, data);
  },

  toggleStatus: (subcategoryId: string, status: 'active' | 'inactive') => {
    return axiosInstance.patch(`/api/v1/subcategories/${subcategoryId}/status`, { status });
  },

  deleteSubcategory: (subcategoryId: string) => {
    return axiosInstance.delete(`/api/v1/subcategories/${subcategoryId}`);
  }
};
