import React from 'react';
import { Filter } from 'lucide-react';

export interface Category {
  category_id: string;
  category_name: string;
}

export interface SubCategory {
  sub_category_id: string;
  sub_category_name: string;
  category_id: string;
}

interface ExploreFiltersProps {
  categories: Category[];
  subCategories: SubCategory[];

  selectedCategory: string;
  setSelectedCategory: (val: string) => void;

  selectedSubCategory: string;
  setSelectedSubCategory: (val: string) => void;

  selectedLevel: string;
  setSelectedLevel: (val: string) => void;

  selectedLanguage: string;
  setSelectedLanguage: (val: string) => void;

  onClearFilters: () => void;
}

const ExploreFilters: React.FC<ExploreFiltersProps> = ({
  categories,
  subCategories,
  selectedCategory,
  setSelectedCategory,
  selectedSubCategory,
  setSelectedSubCategory,
  selectedLevel,
  setSelectedLevel,
  selectedLanguage,
  setSelectedLanguage,
  onClearFilters,
}) => {
  const filteredSubCategories = selectedCategory
    ? subCategories.filter(s => s.category_id === selectedCategory)
    : subCategories;

  return (
    <div className="w-full lg:w-72 xl:w-80 shrink-0 space-y-6">
      <div className="bg-white p-5 lg:p-6 rounded-2xl border border-slate-200 shadow-sm space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between pb-2">
          <div className="flex items-center gap-2">
            <Filter className="h-5 w-5 text-slate-800" />
            <h3 className="font-bold text-slate-800">Filters</h3>
          </div>
          <button
            onClick={onClearFilters}
            className="text-sm text-blue-600 hover:text-blue-700 hover:underline font-medium"
          >
            Clear all
          </button>
        </div>

        {/* Category */}
        <div className="space-y-3">
          <label className="text-sm font-bold text-slate-700">Category</label>
          <select
            className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
            value={selectedCategory}
            onChange={(e) => {
              setSelectedCategory(e.target.value);
              setSelectedSubCategory('');
            }}
          >
            <option value="">All Categories</option>
            {categories.map(c => (
              <option key={c.category_id} value={c.category_id}>{c.category_name}</option>
            ))}
          </select>
        </div>

        {/* Sub Category */}
        {selectedCategory && filteredSubCategories.length > 0 && (
          <div className="space-y-3">
            <label className="text-sm font-bold text-slate-700">Sub-category</label>
            <select
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
              value={selectedSubCategory}
              onChange={(e) => setSelectedSubCategory(e.target.value)}
            >
              <option value="">All Sub-categories</option>
              {filteredSubCategories.map(s => (
                <option key={s.sub_category_id} value={s.sub_category_id}>{s.sub_category_name}</option>
              ))}
            </select>
          </div>
        )}

        {/* Skill Level Checkboxes */}
        <div className="space-y-3">
          <label className="text-sm font-bold text-slate-700">Skill Level</label>
          <div className="space-y-2.5 pt-1">
            {['beginner', 'intermediate', 'advanced'].map((lvl) => (
              <label key={lvl} className="flex items-center gap-3 cursor-pointer group">
                <div className="relative flex items-center justify-center">
                  <input
                    type="checkbox"
                    checked={selectedLevel === lvl}
                    onChange={() => setSelectedLevel(selectedLevel === lvl ? '' : lvl)}
                    className="peer appearance-none h-4 w-4 rounded border border-slate-300 checked:bg-blue-600 checked:border-blue-600 focus:ring-2 focus:ring-blue-500/30 transition-all cursor-pointer"
                  />
                  <svg
                    className={`absolute w-3 h-3 text-white pointer-events-none transition-opacity duration-200 ${selectedLevel === lvl ? 'opacity-100' : 'opacity-0'}`}
                    viewBox="0 0 14 10"
                    fill="none"
                    xmlns="http://www.w3.org/2000/svg"
                  >
                    <path d="M1 5L5 9L13 1" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                  </svg>
                </div>
                <span className={`text-sm transition-colors ${selectedLevel === lvl ? 'text-blue-700 font-bold' : 'text-slate-600 group-hover:text-slate-900'}`}>
                  {lvl.charAt(0).toUpperCase() + lvl.slice(1)}
                </span>
              </label>
            ))}
          </div>
        </div>

        {/* Language */}
        <div className="space-y-3">
          <label className="text-sm font-bold text-slate-700">Language</label>
          <select
            className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
            value={selectedLanguage}
            onChange={(e) => setSelectedLanguage(e.target.value)}
          >
            <option value="">All Languages</option>
            <option value="English">English</option>
            <option value="Spanish">Spanish</option>
            <option value="French">French</option>
            <option value="German">German</option>
            <option value="Hindi">Hindi</option>
          </select>
        </div>

        <button
          onClick={() => {
            // Optional: trigger manual fetch if needed, 
            // but assuming it's auto-fetched based on state changes.
          }}
          className="w-full mt-4 rounded-lg bg-blue-700 py-3 text-sm font-bold text-white hover:bg-blue-800 transition shadow-sm"
        >
          Apply Filters
        </button>
      </div>
    </div>
  );
};

export default ExploreFilters;
