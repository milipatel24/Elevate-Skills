// src/hooks/instructor/useCategories.ts
import { useQuery } from '@tanstack/react-query';
import { fetchCategories, fetchSubcategories } from '@/api/instructor';

export const useCategories = () => {
  return useQuery({
    queryKey: ['categories'],
    queryFn: fetchCategories,
    staleTime: 1000 * 60 * 30,
    // Extract items from the paginated response
    select: (data: any) => {
      const items = Array.isArray(data) ? data : data?.items || data?.data?.items || data?.data || [];
      // Only return active categories
      return items.filter((c: any) => c.status === 'active');
    },
  });
};

export const useSubcategories = (categoryId?: string) => {
  return useQuery({
    queryKey: ['subcategories', categoryId || 'all'],
    queryFn: () => fetchSubcategories(categoryId),
    // Always fetch — we need subcategories even on create page for when user selects a category
    enabled: true,
    staleTime: 1000 * 60 * 30,
    select: (data: any) => {
      const items = Array.isArray(data) ? data : data?.items || data?.data?.items || data?.data || [];
      // Only return active subcategories
      return items.filter((s: any) => s.status === 'active');
    },
  });
};
