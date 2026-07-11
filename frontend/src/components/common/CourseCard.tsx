import React from 'react';
import { PlayCircle } from 'lucide-react';

interface CourseCardProps {
  title: string;
  thumbnailUrl?: string | null;
  instructorName?: string | null;
  progressPercentage?: number;
  price?: number;
  categoryName?: string;

  showContinueButton?: boolean;
  onClick?: () => void;
}

const CourseCard: React.FC<CourseCardProps> = ({
  title,
  thumbnailUrl,
  instructorName,
  progressPercentage,
  price,
  categoryName,

  showContinueButton,
  onClick,
}) => {
  return (
    <div
      onClick={onClick}
      className="group flex flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm transition-all hover:shadow-md cursor-pointer h-full"
    >
      <div className="relative h-40 w-full shrink-0 overflow-hidden bg-slate-200">
        <img
          src={thumbnailUrl || 'https://images.unsplash.com/photo-1633356122544-f134324a6cee?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80'}
          alt={title}
          className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
        />
        <div className="absolute inset-0 bg-slate-900/10 transition-colors duration-300 group-hover:bg-transparent"></div>

        {categoryName && (
          <div className="absolute top-3 left-3 rounded-full bg-blue-600 px-2.5 py-1 text-[10px] font-bold text-white uppercase tracking-wider shadow-sm">
            {categoryName}
          </div>
        )}

        <div className="absolute bottom-3 right-3 flex h-10 w-10 items-center justify-center rounded-full bg-white/90 text-blue-600 shadow-md backdrop-blur-sm transition-transform group-hover:scale-110">
          <PlayCircle className="h-6 w-6" />
        </div>
      </div>

      <div className="flex flex-1 flex-col p-5">
        <h3 className="mb-1 line-clamp-2 text-base font-bold leading-tight text-slate-900">
          {title}
        </h3>
        <p className="mb-4 text-xs font-medium text-slate-500">
          {instructorName || 'Instructor'}
        </p>

        <div className="mt-auto space-y-4">
          {progressPercentage !== undefined ? (
            <div className="space-y-1.5">
              <div className="flex items-center justify-between text-[11px] font-bold text-slate-700">
                <span>Progress</span>
                <span className="text-blue-600">{Math.round(progressPercentage)}%</span>
              </div>
              <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-blue-600 transition-all duration-500"
                  style={{ width: `${progressPercentage}%` }}
                ></div>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-between">
              <span className="text-sm font-bold text-slate-900">
                {price && price > 0 ? `₹ ${price}` : 'Free'}
              </span>
            </div>
          )}

          {showContinueButton && (
            <button className="w-full rounded-lg border border-blue-200 bg-white py-2 text-sm font-semibold text-blue-600 transition-colors hover:bg-blue-50">
              Continue Learning
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default CourseCard;
