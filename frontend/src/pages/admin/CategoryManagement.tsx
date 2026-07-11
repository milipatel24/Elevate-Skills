import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import Button from '@/components/ui/Button';
import SearchInput from '@/components/ui/SearchInput';
import Pagination from '@/components/common/Pagination';
import { Plus } from 'lucide-react';

// Categories imports
import CategoryTable from '@/components/admin/categories/CategoryTable';
import CategoryFormModal from '@/components/admin/categories/CategoryFormModal';
import type { Category } from '@/components/admin/categories/CategoryFormModal';
import { categoryService } from '@/services/categoryService';

// Subcategories imports
import SubcategoryTable from '@/components/admin/categories/SubcategoryTable';
import SubcategoryFormModal from '@/components/admin/categories/SubcategoryFormModal';
import type { SubCategory } from '@/components/admin/categories/SubcategoryFormModal';
import { subcategoryService } from '@/services/subcategoryService';

const CategoryManagement: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const queryClient = useQueryClient();

  const activeTab = searchParams.get('tab') || 'categories';
  const page = parseInt(searchParams.get('page') || '1', 10);
  const search = searchParams.get('search') || '';

  const [searchInput, setSearchInput] = useState(search);

  useEffect(() => {
    setSearchInput(search);
  }, [search]);

  // Modal State for Categories
  const [isCatModalOpen, setIsCatModalOpen] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState<Category | null>(null);

  // Modal State for Subcategories
  const [isSubCatModalOpen, setIsSubCatModalOpen] = useState(false);
  const [selectedSubcategory, setSelectedSubcategory] = useState<SubCategory | null>(null);

  const [modalLoading, setModalLoading] = useState(false);
  const [modalError, setModalError] = useState('');

  // Fetch all categories once for the subcategory dropdown mapping
  const { data: allCategories = [] } = useQuery({
    queryKey: ['adminAllCategories'],
    queryFn: async () => {
      const res = await categoryService.getCategories({ limit: 100 });
      const data = res.data.data || res.data;
      return (data.items || []) as Category[];
    }
  });

  const { data: tableData, isLoading: loading, error: queryError, refetch } = useQuery({
    queryKey: ['adminTaxonomy', activeTab, page, search],
    queryFn: async () => {
      if (activeTab === 'categories') {
        const response = await categoryService.getCategories({ page, limit: 10, search });
        const data = response.data.data || response.data;
        return {
          items: data.items || [],
          totalPages: data.pagination?.total_pages || 1
        };
      } else {
        const response = await subcategoryService.getSubcategories({ page, limit: 10, search });
        const data = response.data.data || response.data;
        return {
          items: data.items || [],
          totalPages: data.pagination?.total_pages || 1
        };
      }
    }
  });

  const categories: Category[] = activeTab === 'categories' ? tableData?.items || [] : [];
  const subcategories: SubCategory[] = activeTab === 'subcategories' ? tableData?.items || [] : [];
  const totalPages = tableData?.totalPages || 1;
  const error = queryError ? (queryError as any).response?.data?.detail || `Failed to load ${activeTab}.` : '';

  const updateParams = (updates: Record<string, string>) => {
    const newParams = new URLSearchParams(searchParams);
    Object.entries(updates).forEach(([key, value]) => {
      if (value) {
        newParams.set(key, value);
      } else {
        newParams.delete(key);
      }
    });
    // Reset page on search or tab change
    if (!updates.page && updates.page !== '') {
      newParams.set('page', '1');
    }
    setSearchParams(newParams);
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    updateParams({ search: searchInput });
  };

  const handleTabChange = (tab: string) => {
    setSearchInput('');
    updateParams({ tab, search: '', page: '1' });
  };

  // --- Category Actions ---
  const handleOpenCatModal = (category?: Category) => {
    setSelectedCategory(category || null);
    setModalError('');
    setIsCatModalOpen(true);
  };

  const handleCatFormSubmit = async (data: { category_name: string; description?: string }) => {
    try {
      setModalLoading(true);
      setModalError('');
      if (selectedCategory) {
        await categoryService.updateCategory(selectedCategory.category_id, data);
      } else {
        await categoryService.createCategory(data);
      }
      setIsCatModalOpen(false);
      refetch();

      // Update the unpaginated dropdown list as well
      queryClient.invalidateQueries({ queryKey: ['adminAllCategories'] });
    } catch (err: any) {
      setModalError(err.response?.data?.detail || 'Failed to save category.');
    } finally {
      setModalLoading(false);
    }
  };

  const handleCatToggleStatus = async (category: Category) => {
    try {
      const newStatus = category.status === 'active' ? 'inactive' : 'active';
      await categoryService.toggleStatus(category.category_id, newStatus);
      refetch();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to toggle status.');
    }
  };

  const handleCatDelete = async (category: Category) => {
    if (!window.confirm(`Are you sure you want to delete "${category.category_name}"?`)) return;
    try {
      await categoryService.deleteCategory(category.category_id);
      refetch();
      queryClient.invalidateQueries({ queryKey: ['adminAllCategories'] });
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to delete category. It may be in use.');
    }
  };

  // --- Subcategory Actions ---
  const handleOpenSubCatModal = (subcategory?: SubCategory) => {
    setSelectedSubcategory(subcategory || null);
    setModalError('');
    setIsSubCatModalOpen(true);
  };

  const handleSubCatFormSubmit = async (data: { category_id: string; sub_category_name: string; description?: string }) => {
    try {
      setModalLoading(true);
      setModalError('');
      if (selectedSubcategory) {
        await subcategoryService.updateSubcategory(selectedSubcategory.sub_category_id, data);
      } else {
        await subcategoryService.createSubcategory(data);
      }
      setIsSubCatModalOpen(false);
      refetch();
    } catch (err: any) {
      setModalError(err.response?.data?.detail || 'Failed to save subcategory.');
    } finally {
      setModalLoading(false);
    }
  };

  const handleSubCatToggleStatus = async (subcategory: SubCategory) => {
    try {
      const newStatus = subcategory.status === 'active' ? 'inactive' : 'active';
      await subcategoryService.toggleStatus(subcategory.sub_category_id, newStatus);
      refetch();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to toggle status.');
    }
  };

  const handleSubCatDelete = async (subcategory: SubCategory) => {
    if (!window.confirm(`Are you sure you want to delete "${subcategory.sub_category_name}"?`)) return;
    try {
      await subcategoryService.deleteSubcategory(subcategory.sub_category_id);
      refetch();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to delete subcategory. It may be in use.');
    }
  };


  return (
    <>
      <div className="space-y-6 pb-10">

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-slate-900">Manage Taxonomy</h2>
            <p className="text-slate-500">Manage course categories and subcategories.</p>
          </div>
          <Button
            className="flex items-center gap-2"
            onClick={() => activeTab === 'categories' ? handleOpenCatModal() : handleOpenSubCatModal()}
          >
            <Plus className="h-4 w-4" />
            {activeTab === 'categories' ? 'Add Category' : 'Add Subcategory'}
          </Button>
        </div>

        {/* Tabs */}
        <div className="border-b border-slate-200">
          <div className="flex gap-6">
            <button
              className={`pb-3 font-semibold text-sm transition-colors relative ${activeTab === 'categories' ? 'text-blue-600' : 'text-slate-500 hover:text-slate-700'
                }`}
              onClick={() => handleTabChange('categories')}
            >
              Categories
              {activeTab === 'categories' && <div className="absolute bottom-0 left-0 w-full h-0.5 bg-blue-600 rounded-t"></div>}
            </button>
            <button
              className={`pb-3 font-semibold text-sm transition-colors relative ${activeTab === 'subcategories' ? 'text-blue-600' : 'text-slate-500 hover:text-slate-700'
                }`}
              onClick={() => handleTabChange('subcategories')}
            >
              Subcategories
              {activeTab === 'subcategories' && <div className="absolute bottom-0 left-0 w-full h-0.5 bg-blue-600 rounded-t"></div>}
            </button>
          </div>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
            {error}
          </div>
        )}

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <form onSubmit={handleSearchSubmit} className="w-full sm:w-80">
            <SearchInput
              placeholder={`Search ${activeTab}...`}
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
            />
          </form>
        </div>

        {activeTab === 'categories' ? (
          <CategoryTable
            categories={categories}
            loading={loading}
            onEdit={handleOpenCatModal}
            onToggleStatus={handleCatToggleStatus}
            onDelete={handleCatDelete}
          />
        ) : (
          <SubcategoryTable
            subcategories={subcategories}
            categories={allCategories} // for name lookup
            loading={loading}
            onEdit={handleOpenSubCatModal}
            onToggleStatus={handleSubCatToggleStatus}
            onDelete={handleSubCatDelete}
          />
        )}

        {!loading && (
          <Pagination
            page={page}
            totalPages={totalPages}
            onPageChange={(newPage) => updateParams({ page: newPage.toString() })}
          />
        )}

      </div>

      <CategoryFormModal
        isOpen={isCatModalOpen}
        category={selectedCategory}
        onClose={() => setIsCatModalOpen(false)}
        onSubmit={handleCatFormSubmit}
        isLoading={modalLoading}
        error={modalError}
      />

      <SubcategoryFormModal
        isOpen={isSubCatModalOpen}
        subcategory={selectedSubcategory}
        categories={allCategories}
        onClose={() => setIsSubCatModalOpen(false)}
        onSubmit={handleSubCatFormSubmit}
        isLoading={modalLoading}
        error={modalError}
      />
    </>
  );
};

export default CategoryManagement;
