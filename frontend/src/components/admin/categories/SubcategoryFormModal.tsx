import React, { useState, useEffect } from 'react';
import Button from '@/components/ui/Button';
import type { Category } from './CategoryFormModal';

export interface SubCategory {
  sub_category_id: string;
  category_id: string;
  sub_category_name: string;
  description: string | null;
  status: string;
  created_at: string;
}

interface SubcategoryFormModalProps {
  isOpen: boolean;
  subcategory: SubCategory | null;
  categories: Category[];
  onClose: () => void;
  onSubmit: (data: { category_id: string; sub_category_name: string; description?: string }) => void;
  isLoading: boolean;
  error: string;
}

const SubcategoryFormModal: React.FC<SubcategoryFormModalProps> = ({
  isOpen,
  subcategory,
  categories,
  onClose,
  onSubmit,
  isLoading,
  error
}) => {
  const [categoryId, setCategoryId] = useState('');
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');

  useEffect(() => {
    if (isOpen) {
      if (subcategory) {
        setCategoryId(subcategory.category_id);
        setName(subcategory.sub_category_name);
        setDescription(subcategory.description || '');
      } else {
        setCategoryId('');
        setName('');
        setDescription('');
      }
    }
  }, [isOpen, subcategory]);

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({ category_id: categoryId, sub_category_name: name, description: description || undefined });
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
        <h3 className="text-lg font-bold text-slate-900 mb-4">
          {subcategory ? 'Edit Subcategory' : 'Create Subcategory'}
        </h3>
        
        {error && (
          <div className="mb-4 rounded bg-red-50 p-3 text-sm text-red-600 border border-red-100">
            {error}
          </div>
        )}
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Parent Category *</label>
            <select
              required
              className="w-full rounded-lg border border-slate-300 p-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
              value={categoryId}
              onChange={(e) => setCategoryId(e.target.value)}
              disabled={isLoading}
            >
              <option value="" disabled>Select a Category...</option>
              {categories.map((cat) => (
                <option key={cat.category_id} value={cat.category_id}>
                  {cat.category_name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Subcategory Name *</label>
            <input
              type="text"
              required
              className="w-full rounded-lg border border-slate-300 p-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              placeholder="e.g. Python"
              value={name}
              onChange={(e) => setName(e.target.value)}
              disabled={isLoading}
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Description (Optional)</label>
            <textarea
              className="w-full rounded-lg border border-slate-300 p-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              placeholder="Brief description"
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              disabled={isLoading}
            />
          </div>
          
          <div className="flex justify-end gap-3 pt-2">
            <Button 
              type="button"
              variant="outlined" 
              onClick={onClose}
              disabled={isLoading}
            >
              Cancel
            </Button>
            <Button 
              type="submit"
              disabled={isLoading || !name.trim() || !categoryId}
            >
              {isLoading ? 'Saving...' : 'Save'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default SubcategoryFormModal;
