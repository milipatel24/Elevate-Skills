// src/components/instructor/QuestionItem.tsx
import React from 'react';
import { Edit2, Trash2 } from 'lucide-react';
import type { QuizQuestion } from '@/api/instructor';

interface Props {
  question: QuizQuestion;
  onEdit: (q: QuizQuestion) => void;
  onDelete: (id: string) => void;
}

const QuestionItem: React.FC<Props> = ({ question, onEdit, onDelete }) => {
  return (
    <div className="flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-4 py-3">
      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-slate-100 text-xs font-semibold text-slate-600">
        {question.sort_order}
      </span>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-slate-800 truncate">{question.question_text}</p>
        <p className="text-xs text-slate-500">
          Answer: <span className={question.correct_answer ? 'text-emerald-600' : 'text-red-600'}>{question.correct_answer ? 'True' : 'False'}</span>
          {' · '}{question.marks} mark{question.marks !== 1 ? 's' : ''}
        </p>
      </div>
      <button type="button" onClick={() => onEdit(question)} className="text-slate-400 hover:text-blue-600"><Edit2 className="h-4 w-4" /></button>
      <button type="button" onClick={() => onDelete(question.question_id)} className="text-slate-400 hover:text-red-500"><Trash2 className="h-4 w-4" /></button>
    </div>
  );
};

export default QuestionItem;
