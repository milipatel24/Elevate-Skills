import React from 'react';
import { Clock, PlayCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { isAuthenticated } from '@/utils/token';

export interface ExploreCourse {
  course_id: string;
  title: string;
  short_description: string | null;
  thumbnail_url: string | null;
  level: string | null;
  language: string | null;
  price: number | null;
  discount_percentage: number | null;
  duration_minutes: number | null;
}

interface ExploreCourseCardProps {
  course: ExploreCourse;
  onClick?: () => void;
}

const ExploreCourseCard: React.FC<ExploreCourseCardProps> = ({ course, onClick }) => {
  const navigate = useNavigate();

  const price = Number(course.price) || 0;
  const discount = Number(course.discount_percentage) || 0;
  const computed = price > 0 ? (discount > 0 ? price * (1 - discount / 100) : price) : 0;
  const finalPrice = Number.isFinite(computed) ? computed : 0;

  const handleCardClick = () => {
    if (onClick) {
      onClick();
      return;
    }
    const targetUrl = `/courses/${course.course_id}`;
    if (isAuthenticated()) {
      navigate(targetUrl);
    } else {
      navigate(`/login?redirect=${encodeURIComponent(targetUrl)}`);
    }
  };

  return (
    <div
      onClick={handleCardClick}
      className="group flex flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm transition-all hover:shadow-lg hover:border-blue-200 cursor-pointer h-full"
    >
      {/* Thumbnail area  */}
      <div className="relative h-44 w-full bg-slate-900 overflow-hidden shrink-0">
        {course.thumbnail_url ? (
          <img
            src={course.thumbnail_url}
            alt={course.title}
            className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-110 opacity-90 group-hover:opacity-100"
          />
        ) : (
          <div className="h-full w-full bg-slate-800 flex items-center justify-center">
            <PlayCircle className="h-12 w-12 text-white/30" />
          </div>
        )}

        {course.level && (
          <div className="absolute top-3 left-3 rounded-md bg-white/90 backdrop-blur-sm px-2 py-1 text-[10px] font-bold text-blue-700 uppercase tracking-wider shadow-sm">
            {course.level}
          </div>
        )}

        {course.discount_percentage && course.discount_percentage > 0 && course.price && course.price > 0 && (
          <div className="absolute top-3 right-3 rounded-md bg-red-600 px-2 py-1 text-[10px] font-bold text-white shadow-sm">
            {Math.round(course.discount_percentage)}% OFF
          </div>
        )}
      </div>

      {/* Content area */}
      <div className="flex flex-1 flex-col p-5">
        <h3 className="line-clamp-2 text-base font-bold text-slate-900 group-hover:text-blue-700 transition-colors mb-2">
          {course.title}
        </h3>

        <p className="line-clamp-2 text-xs text-slate-500 mb-4 flex-1">
          {course.short_description || "A comprehensive course designed to build your skills."}
        </p>

        <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-500 mb-4 font-medium">
          {course.duration_minutes && (
            <span className="flex items-center gap-1 bg-slate-100 px-2 py-1 rounded">
              <Clock className="h-3 w-3" /> {Math.floor(course.duration_minutes / 60)}h {course.duration_minutes % 60}m
            </span>
          )}
          {course.language && (
            <span className="bg-slate-100 px-2 py-1 rounded">{course.language}</span>
          )}
        </div>

        <div className="mt-auto pt-4 border-t border-slate-100 flex items-center justify-between">
          <div className="flex items-end gap-2">
            <span className="text-lg font-extrabold text-slate-900">
              {finalPrice > 0 ? `₹ ${Number(finalPrice).toFixed(2)}` : 'Free'}
            </span>
            {discount > 0 && price > 0 && (
              <span className="text-xs font-medium text-slate-400 line-through mb-0.5">
                ₹{Number(price).toFixed(2)}
              </span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExploreCourseCard;
