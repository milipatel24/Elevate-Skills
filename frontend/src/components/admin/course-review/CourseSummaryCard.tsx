import React from 'react';
import { Tag, BookOpen, Globe, Clock, Layers } from 'lucide-react';

interface CourseSummaryProps {
  course: {
    title: string;
    description: string | null;
    short_description: string | null;
    thumbnail_url: string | null;
    price: number | null;
    discount_percentage: number | null;
    level: string | null;
    language: string | null;
    duration_minutes: number | null;
    category: { category_name: string } | null;
    sub_category: { sub_category_name: string } | null;
  };
}

const CourseSummaryCard: React.FC<CourseSummaryProps> = ({ course }) => {
  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      <div className="h-64 w-full bg-slate-100 flex items-center justify-center border-b border-slate-200">
        {course.thumbnail_url ? (
          <img src={course.thumbnail_url} alt={course.title} className="h-full w-full object-cover" />
        ) : (
          <Layers className="h-16 w-16 text-slate-300" />
        )}
      </div>
      
      <div className="p-6 space-y-6">
        <div>
          <h3 className="text-2xl font-bold text-slate-900 mb-2">{course.title}</h3>
          <p className="text-slate-600">{course.short_description || 'No short description provided.'}</p>
        </div>
        
        <div className="flex flex-wrap gap-4 py-4 border-y border-slate-100">
          <div className="flex items-center gap-2 text-sm text-slate-700">
            <Tag className="h-4 w-4 text-slate-400" />
            <span className="font-medium">{course.category?.category_name || 'Uncategorized'}</span>
            {course.sub_category && <span className="text-slate-400">&bull; {course.sub_category.sub_category_name}</span>}
          </div>
          <div className="flex items-center gap-2 text-sm text-slate-700">
            <BookOpen className="h-4 w-4 text-slate-400" />
            <span className="font-medium">{course.level || 'All Levels'}</span>
          </div>
          <div className="flex items-center gap-2 text-sm text-slate-700">
            <Globe className="h-4 w-4 text-slate-400" />
            <span className="font-medium">{course.language || 'Not specified'}</span>
          </div>
          <div className="flex items-center gap-2 text-sm text-slate-700">
            <Clock className="h-4 w-4 text-slate-400" />
            <span className="font-medium">
              {course.duration_minutes 
                ? `${Math.floor(course.duration_minutes / 60)}h ${course.duration_minutes % 60}m` 
                : 'Duration unknown'}
            </span>
          </div>
        </div>

        <div>
          <h4 className="font-bold text-slate-800 mb-2">Description</h4>
          <div className="prose prose-slate prose-sm max-w-none">
            {course.description ? (
              <div dangerouslySetInnerHTML={{ __html: course.description }} />
            ) : (
              <p className="text-slate-500 italic">No detailed description provided.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default CourseSummaryCard;
