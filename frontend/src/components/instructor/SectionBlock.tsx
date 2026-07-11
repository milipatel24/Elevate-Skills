// src/components/instructor/SectionBlock.tsx
import React, { useState } from 'react';
import { DndContext, closestCenter, type DragEndEvent } from '@dnd-kit/core';
import { SortableContext, verticalListSortingStrategy, arrayMove } from '@dnd-kit/sortable';
import { Edit2, Trash2, Plus, ChevronDown, ChevronRight } from 'lucide-react';
import SortableLessonItem from './SortableLessonItem';
import Button from '@/components/ui/Button';
import Spinner from '@/components/common/Spinner';
import { useLessons, useCreateLesson, useDeleteLesson, useReorderLessons } from '@/hooks/instructor/useLessons';
import type { Section, Lesson } from '@/api/instructor';

interface Props {
  section: Section;
  courseId: string;
  onEditSection: (s: Section) => void;
  onDeleteSection: (id: string) => void;
  onEditLesson: (sectionId: string, lesson: Lesson) => void;
  onAddVideo: (lesson: Lesson) => void;
  onAddArticle: (lesson: Lesson) => void;
  onEditContent: (lesson: Lesson) => void;
  onDeleteContent: (lesson: Lesson) => void;
}

const SectionBlock: React.FC<Props> = ({ section, courseId, onEditSection, onDeleteSection, onEditLesson, onAddVideo, onAddArticle, onEditContent, onDeleteContent }) => {
  const [expanded, setExpanded] = useState(true);
  const [addTitle, setAddTitle] = useState('');
  const { data: lessons = [], isLoading } = useLessons(courseId, section.section_id);
  const createLesson = useCreateLesson(courseId, section.section_id);
  const deleteLesson = useDeleteLesson(courseId, section.section_id);
  const reorder = useReorderLessons(courseId, section.section_id);

  const handleAddLesson = () => {
    if (!addTitle.trim()) return;
    createLesson.mutate({ title: addTitle.trim() }, { onSuccess: () => setAddTitle('') });
  };

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    if (!over || active.id === over.id) return;
    const oldIdx = lessons.findIndex((l) => l.lesson_id === active.id);
    const newIdx = lessons.findIndex((l) => l.lesson_id === over.id);
    const reordered = arrayMove(lessons, oldIdx, newIdx);
    reorder.mutate(reordered.map((l, i) => ({ lesson_id: l.lesson_id, sort_order: i + 1 })));
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-white">
      <div className="flex items-center gap-2 px-4 py-3 border-b border-slate-100">
        <button type="button" onClick={() => setExpanded(!expanded)} className="text-slate-400">
          {expanded ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
        </button>
        <h3 className="flex-1 font-semibold text-slate-800">{section.title}</h3>
        <button type="button" onClick={() => onEditSection(section)} className="text-slate-400 hover:text-blue-600"><Edit2 className="h-4 w-4" /></button>
        <button type="button" onClick={() => onDeleteSection(section.section_id)} className="text-slate-400 hover:text-red-500"><Trash2 className="h-4 w-4" /></button>
      </div>

      {expanded && (
        <div className="space-y-2 p-4">
          {section.description && <p className="text-xs text-slate-500 mb-2">{section.description}</p>}
          {isLoading && <Spinner size="sm" />}

          <DndContext collisionDetection={closestCenter} onDragEnd={handleDragEnd}>
            <SortableContext items={lessons.map((l) => l.lesson_id)} strategy={verticalListSortingStrategy}>
              {lessons.map((lesson) => (
                <SortableLessonItem
                  key={lesson.lesson_id}
                  lesson={lesson}
                  onEdit={(l) => onEditLesson(section.section_id, l)}
                  onDelete={(id) => deleteLesson.mutate(id)}
                  onAddVideo={onAddVideo}
                  onAddArticle={onAddArticle}
                  onEditContent={onEditContent}
                  onDeleteContent={onDeleteContent}
                />
              ))}
            </SortableContext>
          </DndContext>

          {lessons.length === 0 && !isLoading && <p className="text-xs text-slate-400">No lessons yet.</p>}

          <div className="flex gap-2 pt-2">
            <input
              value={addTitle}
              onChange={(e) => setAddTitle(e.target.value)}
              placeholder="New lesson title"
              className="flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), handleAddLesson())}
            />
            <Button variant="primary" className="!py-1.5 !px-3 text-xs flex items-center gap-1" onClick={handleAddLesson} disabled={createLesson.isPending}>
              <Plus className="h-3.5 w-3.5" /> Add
            </Button>
          </div>
        </div>
      )}
    </div>
  );
};

export default SectionBlock;
