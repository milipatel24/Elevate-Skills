import React from 'react';
import { Edit2, Power, Trash2 } from 'lucide-react';
import type { Category } from './CategoryFormModal';

interface CategoryTableProps {
  categories: Category[];
  loading: boolean;
  onEdit: (category: Category) => void;
  onToggleStatus: (category: Category) => void;
  onDelete: (category: Category) => void;
}

const CategoryTable: React.FC<CategoryTableProps> = ({
  categories,
  loading,
  onEdit,
  onToggleStatus,
  onDelete
}) => {
  const getStatusBadge = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'active':
        return <span className="inline-flex rounded-full bg-green-100 px-2 py-1 text-xs font-semibold text-green-700">Active</span>;
      case 'inactive':
        return <span className="inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700">Inactive</span>;
      default:
        return <span className="inline-flex rounded-full bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-700">{status}</span>;
    }
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-x-auto">
      <table className="w-full text-left text-sm text-slate-600">
        <thead className="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-200">
          <tr>
            <th className="px-6 py-4 font-medium">Category Name</th>
            <th className="px-6 py-4 font-medium">Description</th>
            <th className="px-6 py-4 font-medium">Status</th>
            <th className="px-6 py-4 font-medium">Created Date</th>
            <th className="px-6 py-4 font-medium text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {loading ? (
            [1, 2, 3, 4, 5].map(i => (
              <tr key={i}>
                <td className="px-6 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-32"></div></td>
                <td className="px-6 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-48"></div></td>
                <td className="px-6 py-4"><div className="h-6 bg-slate-200 rounded-full animate-pulse w-16"></div></td>
                <td className="px-6 py-4"><div className="h-4 bg-slate-200 rounded animate-pulse w-24"></div></td>
                <td className="px-6 py-4"><div className="h-8 bg-slate-200 rounded animate-pulse w-24 ml-auto"></div></td>
              </tr>
            ))
          ) : categories.length === 0 ? (
            <tr>
              <td colSpan={5} className="px-6 py-12 text-center text-slate-500">No categories found.</td>
            </tr>
          ) : (
            categories.map((category) => (
              <tr key={category.category_id} className="hover:bg-slate-50 transition-colors">
                <td className="px-6 py-4 font-medium text-slate-900">
                  {category.category_name}
                </td>
                <td className="px-6 py-4 max-w-xs truncate" title={category.description || ''}>
                  {category.description || '-'}
                </td>
                <td className="px-6 py-4">
                  {getStatusBadge(category.status)}
                </td>
                <td className="px-6 py-4">
                  {new Date(category.created_at).toLocaleDateString()}
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex justify-end gap-2">
                    <button 
                      onClick={() => onEdit(category)}
                      className="p-1.5 text-blue-600 hover:bg-blue-50 rounded transition"
                      title="Edit Category"
                    >
                      <Edit2 className="h-4 w-4" />
                    </button>
                    <button 
                      onClick={() => onToggleStatus(category)}
                      className={`p-1.5 rounded transition ${category.status === 'active' ? 'text-amber-600 hover:bg-amber-50' : 'text-green-600 hover:bg-green-50'}`}
                      title={category.status === 'active' ? 'Deactivate' : 'Activate'}
                    >
                      <Power className="h-4 w-4" />
                    </button>
                    <button 
                      onClick={() => onDelete(category)}
                      className="p-1.5 text-red-600 hover:bg-red-50 rounded transition"
                      title="Delete Category"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
};

export default CategoryTable;
