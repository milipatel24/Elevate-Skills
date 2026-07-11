import React from 'react';
import { FileQuestion } from 'lucide-react';

interface QuizSummaryCardProps {
  quiz: {
    title: string;
    total_marks: number;
    passing_marks: number;
    time_limit_minutes: number;
  } | null;
}

const QuizSummaryCard: React.FC<QuizSummaryCardProps> = ({ quiz }) => {
  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      <div className="border-b border-slate-200 p-5 bg-slate-50">
        <h4 className="font-bold text-slate-800 text-lg flex items-center gap-2">
          <FileQuestion className="h-5 w-5 text-purple-600" />
          Course Quiz
        </h4>
      </div>
      <div className="p-5">
        {quiz ? (
          <div className="bg-purple-50 rounded-lg border border-purple-100 p-4">
            <h5 className="font-bold text-slate-800 mb-3">{quiz.title}</h5>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              <div>
                <p className="text-xs text-slate-500 uppercase tracking-wider font-semibold">Total Marks</p>
                <p className="text-sm font-medium text-slate-800">{quiz.total_marks}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500 uppercase tracking-wider font-semibold">Passing Marks</p>
                <p className="text-sm font-medium text-slate-800">{quiz.passing_marks}</p>
              </div>
              <div>
                <p className="text-xs text-slate-500 uppercase tracking-wider font-semibold">Time Limit</p>
                <p className="text-sm font-medium text-slate-800">{quiz.time_limit_minutes} mins</p>
              </div>
            </div>
          </div>
        ) : (
          <p className="text-slate-500 text-center py-4">No quiz added.</p>
        )}
      </div>
    </div>
  );
};

export default QuizSummaryCard;
