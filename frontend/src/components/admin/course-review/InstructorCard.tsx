import React from 'react';
import { User } from 'lucide-react';

interface InstructorCardProps {
  instructor: {
    instructor_profile_id: string;
    full_name: string;
    email: string;
    expertise: string | null;
  } | null;
}

const InstructorCard: React.FC<InstructorCardProps> = ({ instructor }) => {
  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      <div className="border-b border-slate-200 p-4 bg-slate-50">
        <h4 className="font-bold text-slate-800">Instructor</h4>
      </div>
      <div className="p-4">
        {instructor ? (
          <div className="flex items-center gap-4">
            <div className="h-12 w-12 rounded-full bg-blue-100 flex items-center justify-center shrink-0">
              <User className="h-6 w-6 text-blue-600" />
            </div>
            <div>
              <p className="font-bold text-slate-900">{instructor.full_name}</p>
              <p className="text-xs text-slate-500 line-clamp-1">{instructor.email}</p>
              {instructor.expertise && (
                <p className="text-xs text-blue-600 font-medium mt-1">{instructor.expertise}</p>
              )}
            </div>
          </div>
        ) : (
          <p className="text-slate-500 italic text-sm">Instructor info not available.</p>
        )}
      </div>
    </div>
  );
};

export default InstructorCard;
