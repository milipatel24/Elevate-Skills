import React from 'react';
import { ChevronDown, FileText } from 'lucide-react';

interface Lesson {
  lesson_id: string;
  title: string;
  is_preview: boolean;
  sort_order: number;
}

interface Section {
  section_id: string;
  title: string;
  sort_order: number;
  lessons: Lesson[];
}

interface SectionAccordionItemProps {
  section: Section;
  isExpanded: boolean;
  onToggle: () => void;
}

const SectionAccordionItem: React.FC<SectionAccordionItemProps> = ({ section, isExpanded, onToggle }) => {
  return (
    <div className="bg-white">
      <button 
        className="w-full flex items-center justify-between p-4 hover:bg-slate-50 transition"
        onClick={onToggle}
      >
        <span className="font-bold text-slate-800 text-left">Section {section.sort_order}: {section.title}</span>
        <div className="flex items-center gap-3">
          <span className="text-xs font-semibold text-slate-500 bg-slate-100 px-2 py-1 rounded">
            {section.lessons?.length || 0} lessons
          </span>
          <ChevronDown 
            className={`h-5 w-5 text-slate-400 transition-transform duration-300 ${
              isExpanded ? 'rotate-180' : ''
            }`} 
          />
        </div>
      </button>
      
      <div 
        className={`transition-all duration-300 ease-in-out overflow-hidden ${
          isExpanded ? 'max-h-[1000px] opacity-100' : 'max-h-0 opacity-0'
        }`}
      >
        <div className="bg-slate-50 px-4 py-3 border-t border-slate-100 space-y-2">
          {section.lessons && section.lessons.map((lesson) => (
            <div key={lesson.lesson_id} className="flex items-center gap-3 p-2 bg-white rounded border border-slate-100 shadow-sm">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded bg-blue-50 text-blue-600">
                <FileText className="h-4 w-4" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-slate-800 line-clamp-1">{lesson.title}</p>
              </div>
              {lesson.is_preview && (
                <span className="text-[10px] font-bold uppercase tracking-wider text-green-600 bg-green-50 px-2 py-0.5 rounded">Preview</span>
              )}
            </div>
          ))}
          {(!section.lessons || section.lessons.length === 0) && (
            <p className="text-sm text-slate-500 italic p-2 text-center">No lessons in this section.</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default SectionAccordionItem;
