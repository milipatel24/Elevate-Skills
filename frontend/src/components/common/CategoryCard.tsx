import React from 'react';
import { Layers } from 'lucide-react';

interface CategoryCardProps {
  categoryId: string;
  categoryName: string;
  description?: string | null;
  onClick: (id: string) => void;
}

const CategoryCard: React.FC<CategoryCardProps> = ({ categoryId, categoryName, description, onClick }) => {
  return (
    <button
      onClick={() => onClick(categoryId)}
      className="flex w-full h-full min-w-[160px] flex-col items-center justify-center gap-3 rounded-xl border border-slate-200 bg-white py-6 px-4 shadow-sm transition-all hover:border-blue-300 hover:shadow-md text-center group cursor-pointer"
    >
      <Layers className="h-8 w-8 text-blue-600 group-hover:scale-110 transition-transform" />
      <span className="text-base font-bold text-slate-800">{categoryName}</span>
      {description && (
        <span className="text-sm text-slate-600 line-clamp-2 mt-1 px-2">{description}</span>
      )}
    </button>
  );
};

export default CategoryCard;
