import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Navbar from '@/components/layout/Navbar';
import { courseService } from '@/services/courseService';
import { Briefcase, GraduationCap, LinkIcon, User, ArrowLeft, Layers } from 'lucide-react';
import ExploreCourseCard, { type ExploreCourse } from '@/components/common/ExploreCourseCard';
import Pagination from '@/components/common/Pagination';

interface Instructor {
  instructor_profile_id: string;
  full_name: string;
  profile_image: string | null;
  qualification: string | null;
  expertise: string | null;
  experience_years: number | null;
  bio: string | null;
  linkedin_url: string | null;
}

const InstructorProfile: React.FC = () => {
  const { instructorId } = useParams<{ instructorId: string }>();
  const navigate = useNavigate();
  const [instructor, setInstructor] = useState<Instructor | null>(null);
  const [courses, setCourses] = useState<ExploreCourse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  useEffect(() => {
    const fetchInstructorAndCourses = async () => {
      try {
        setLoading(true);
        setError('');
        
        const [instRes, coursesRes] = await Promise.all([
          courseService.getPublicInstructor(instructorId!),
          courseService.getPublicCourses({ instructor_id: instructorId!, page: currentPage.toString(), limit: '6' })
        ]);
        
        setInstructor(instRes.data.data || instRes.data);
        const courseData = coursesRes.data.data?.items || coursesRes.data.items || [];
        setCourses(courseData);
        
        const total = coursesRes.data.data?.pagination?.total_pages || coursesRes.data.pagination?.total_pages || 1;
        setTotalPages(total);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load instructor profile.');
      } finally {
        setLoading(false);
      }
    };

    if (instructorId) fetchInstructorAndCourses();
  }, [instructorId, currentPage]);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex items-center justify-center">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        </div>
      </div>
    );
  }

  if (error || !instructor) {
    return (
      <div className="min-h-screen bg-slate-50 flex flex-col">
        <Navbar />
        <div className="flex-1 flex flex-col items-center justify-center p-8 text-center">
          <User className="h-16 w-16 text-slate-300 mb-4" />
          <h2 className="text-xl font-bold text-slate-900 mb-2">Instructor Not Found</h2>
          <p className="text-sm text-red-600 mb-6">{error || 'This instructor profile does not exist.'}</p>
          <button 
            onClick={() => navigate(-1)}
            className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition"
          >
            Go Back
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans text-slate-800">
      <Navbar />
      
      {/* Header */}
      <div className="bg-slate-900 text-white pb-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-8 py-10">
          <button 
            onClick={() => navigate(-1)}
            className="flex items-center gap-2 text-sm text-slate-400 hover:text-white transition mb-10"
          >
            <ArrowLeft className="h-4 w-4" /> Back
          </button>

          <div className="flex flex-col sm:flex-row items-center sm:items-start gap-8">
            <div className="h-32 w-32 rounded-full shrink-0 overflow-hidden border-4 border-slate-800 shadow-xl bg-lime-400 flex items-center justify-center text-slate-900 text-4xl font-bold">
              {instructor.profile_image ? (
                <img src={instructor.profile_image} alt={instructor.full_name} className="h-full w-full object-cover" />
              ) : (
                instructor.full_name.substring(0, 2).toUpperCase()
              )}
            </div>
            <div className="text-center sm:text-left mt-3">
              <h1 className="text-4xl font-bold">{instructor.full_name}</h1>
              {instructor.expertise && (
                <p className="mt-2 text-blue-500 font-bold text-sm uppercase tracking-wider">{instructor.expertise}</p>
              )}
              {instructor.qualification && (
                <p className="mt-1 text-slate-400 text-sm">{instructor.qualification}</p>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-8 -mt-12 w-full mb-20 flex-1">
        {/* Stats Row */}
        <div className="flex flex-wrap items-center gap-5 mb-12">
          {instructor.experience_years !== null && instructor.experience_years !== undefined && (
            <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white px-6 py-4 shadow-sm w-full sm:w-auto transition-transform hover:shadow-md">
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-blue-50 text-blue-600">
                <Briefcase className="h-6 w-6" />
              </div>
              <div>
                <p className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Experience</p>
                <p className="text-lg font-extrabold text-slate-900">{instructor.experience_years} years</p>
              </div>
            </div>
          )}
          {instructor.qualification && (
            <div className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white px-6 py-4 shadow-sm w-full sm:w-auto transition-transform hover:shadow-md">
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600">
                <GraduationCap className="h-6 w-6" />
              </div>
              <div>
                <p className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Qualification</p>
                <p className="text-lg font-extrabold text-slate-900">{instructor.qualification}</p>
              </div>
            </div>
          )}
          {instructor.linkedin_url && (
            <a 
              href={instructor.linkedin_url} 
              target="_blank" 
              rel="noopener noreferrer"
              className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white px-6 py-4 shadow-sm hover:shadow-md transition w-full sm:w-auto"
            >
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-sky-50 text-sky-600">
                <LinkIcon className="h-6 w-6" />
              </div>
              <div>
                <p className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">LinkedIn</p>
                <p className="text-sm font-extrabold text-sky-600">View Profile</p>
              </div>
            </a>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
          {/* Left Column - Bio */}
          <div className="lg:col-span-1">
            <h2 className="text-xl font-bold text-slate-900 mb-6 border-b border-slate-200 pb-3">About Instructor</h2>
            {instructor.bio ? (
              <p className="text-sm text-slate-600 leading-relaxed whitespace-pre-wrap">{instructor.bio}</p>
            ) : (
              <div className="rounded-xl border border-slate-100 bg-slate-50 p-6 text-center text-slate-400">
                <User className="h-8 w-8 mx-auto mb-2 opacity-20" />
                <p className="text-sm italic">No biography provided.</p>
              </div>
            )}
          </div>
          
          {/* Right Column - Courses */}
          <div className="lg:col-span-2">
            <div className="flex items-center justify-between mb-6 border-b border-slate-200 pb-3">
              <h2 className="text-xl font-bold text-slate-900">Instructor Courses</h2>
              <span className="bg-blue-100 text-blue-700 font-bold px-3 py-1 rounded-full text-xs">
                {courses.length} {courses.length === 1 ? 'Course' : 'Courses'}
              </span>
            </div>
            
            {courses.length > 0 ? (
              <div className="space-y-8">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {courses.map((course) => (
                    <ExploreCourseCard key={course.course_id} course={course} />
                  ))}
                </div>
                
                {totalPages > 1 && (
                  <Pagination
                    page={currentPage}
                    totalPages={totalPages}
                    onPageChange={setCurrentPage}
                  />
                )}
              </div>
            ) : (
              <div className="text-center p-12 border border-slate-200 rounded-xl bg-slate-50 flex flex-col items-center">
                <Layers className="h-12 w-12 text-slate-300 mb-4" />
                <h3 className="text-lg font-bold text-slate-700 mb-2">No Courses Yet</h3>
                <p className="text-slate-500 text-sm max-w-sm">This instructor hasn't published any courses yet. Check back later!</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default InstructorProfile;
