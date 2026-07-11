import React, { useState } from 'react';
import SectionAccordionItem from './SectionAccordionItem.tsx';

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

interface CurriculumAccordionProps {
  sections: Section[];
}

const CurriculumAccordion: React.FC<CurriculumAccordionProps> = ({ sections }) => {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set());

  const toggleSection = (sectionId: string) => {
    const newSet = new Set(expandedSections);
    if (newSet.has(sectionId)) {
      newSet.delete(sectionId);
    } else {
      newSet.add(sectionId);
    }
    setExpandedSections(newSet);
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      <div className="border-b border-slate-200 p-5 bg-slate-50 flex justify-between items-center">
        <h4 className="font-bold text-slate-800 text-lg">Curriculum</h4>
        <span className="text-sm font-medium text-slate-500">{sections?.length || 0} Sections</span>
      </div>
      <div className="p-0">
        {sections && sections.length > 0 ? (
          <div className="divide-y divide-slate-100">
            {sections.map((section) => (
              <SectionAccordionItem 
                key={section.section_id} 
                section={section} 
                isExpanded={expandedSections.has(section.section_id)}
                onToggle={() => toggleSection(section.section_id)}
              />
            ))}
          </div>
        ) : (
          <div className="p-8 text-center text-slate-500">
            No curriculum added to this course yet.
          </div>
        )}
      </div>
    </div>
  );
};

export default CurriculumAccordion;
