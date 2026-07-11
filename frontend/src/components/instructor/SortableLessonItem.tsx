// src/components/instructor/SortableLessonItem.tsx
import React from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { GripVertical, Edit2, Trash2, Eye, Video, BookOpen } from 'lucide-react';
import type { Lesson } from '@/api/instructor';

import StatusBadge from '@/components/common/StatusBadge';
import Button from '@/components/ui/Button';

interface Props {
  lesson: Lesson;
  onEdit: (lesson: Lesson) => void;
  onDelete: (lessonId: string) => void;
  onAddVideo: (lesson: Lesson) => void;
  onAddArticle: (lesson: Lesson) => void;
  onEditContent: (lesson: Lesson) => void;
}

const SortableLessonItem: React.FC<Props> = ({ lesson, onEdit, onDelete, onAddVideo, onAddArticle, onEditContent }) => {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: lesson.lesson_id });
  const style = { transform: CSS.Transform.toString(transform), transition, opacity: isDragging ? 0.5 : 1 };

  return (
    <div ref={setNodeRef} style={style} className="flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm">
      <button type="button" {...attributes} {...listeners} className="cursor-grab text-slate-400 hover:text-slate-600">
        <GripVertical className="h-4 w-4" />
      </button>
      <span className="flex-1 truncate font-medium text-slate-800">{lesson.title}</span>

      {lesson.is_preview && <span title="Preview"><Eye className="h-3.5 w-3.5 text-blue-500" /></span>}

      {/* Content actions — add or manage content */}
      <div className="flex items-center gap-2 border-r border-slate-200 pr-2">
        {!lesson.content_type ? (
          <>
            <Button variant="outlined" className="!py-1 !px-2 text-xs" onClick={() => onAddVideo(lesson)}>Add Video</Button>
            <Button variant="outlined" className="!py-1 !px-2 text-xs" onClick={() => onAddArticle(lesson)}>Add Article</Button>
          </>
        ) : (
          <>
            <StatusBadge status="active" label={lesson.content_type.toUpperCase()} />
            <button type="button" onClick={() => onEditContent(lesson)} className="text-slate-400 hover:text-blue-600" title="Edit content">
              {lesson.content_type === 'video' ? <Video className="h-4 w-4" /> : <BookOpen className="h-4 w-4" />}
            </button>
          </>
        )}
      </div>

      {/* Lesson-level actions — exactly one edit and one delete */}
      <button type="button" onClick={() => onEdit(lesson)} className="text-slate-400 hover:text-blue-600 ml-1" title="Edit lesson">
        <Edit2 className="h-4 w-4" />
      </button>
      <button type="button" onClick={() => onDelete(lesson.lesson_id)} className="text-slate-400 hover:text-red-500" title="Delete lesson">
        <Trash2 className="h-4 w-4" />
      </button>
    </div>
  );
};

export default SortableLessonItem;
