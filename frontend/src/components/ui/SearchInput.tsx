import React from 'react';
import { Search } from 'lucide-react';

interface SearchInputProps extends React.InputHTMLAttributes<HTMLInputElement> { }

const SearchInput: React.FC<SearchInputProps> = ({ className = '', ...props }) => {
  return (
    <div className={`relative flex items-center ${className}`}>
      <Search className="absolute left-3 h-4 w-4 text-slate-400" />
      <input
        type="text"
        className="h-10 w-full rounded-full bg-slate-100 pl-10 pr-4 text-sm text-slate-800 placeholder-slate-400 outline-none focus:bg-white focus:ring-2 focus:ring-blue-600 transition-all"
        {...props}
      />
    </div>
  );
};

export default SearchInput;
