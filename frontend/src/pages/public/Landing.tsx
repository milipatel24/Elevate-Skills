import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import Navbar from '@/components/layout/Navbar';
import HeroSection from '@/components/common/HeroSection';
import ExploreCourseCard from '@/components/common/ExploreCourseCard';
import type { ExploreCourse } from '@/components/common/ExploreCourseCard';
import CategoryCard from '@/components/common/CategoryCard';
import { courseService } from '@/services/courseService';
import { isAuthenticated } from '@/utils/token';

interface Category {
  category_id: string;
  category_name: string;
  description: string | null;
}

const Landing: React.FC = () => {
  const [categories, setCategories] = useState<Category[]>([]);
  const [courses, setCourses] = useState<ExploreCourse[]>([]);
  const [loadingCategories, setLoadingCategories] = useState(true);
  const [loadingCourses, setLoadingCourses] = useState(true);
  const [categoriesError, setCategoriesError] = useState('');
  const [coursesError, setCoursesError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const res = await courseService.getCategories({ status_filter: 'active', limit: '8' });
        setCategories(res.data.data?.items || res.data.items || []);
      } catch (err) {
        setCategoriesError('Failed to load categories.');
      } finally {
        setLoadingCategories(false);
      }
    };

    const fetchCourses = async () => {
      try {
        const res = await courseService.getPublicCourses({ page: '1', limit: '8' });
        setCourses(res.data.data?.items || res.data.items || []);
      } catch (err) {
        setCoursesError('Failed to load courses.');
      } finally {
        setLoadingCourses(false);
      }
    };

    fetchCategories();
    fetchCourses();
  }, []);

  const handleCategoryClick = (categoryId: string) => {
    const targetUrl = `/student/explore?category=${categoryId}`;
    if (isAuthenticated()) {
      navigate(targetUrl);
    } else {
      navigate(`/login?redirect=${encodeURIComponent(targetUrl)}`);
    }
  };

  return (
    <div className="min-h-screen w-full bg-slate-50 font-sans text-slate-800">
      <Navbar />
      <main>
        <HeroSection />

        {/* Categories Section */}
        <section className="py-16 px-4 sm:px-8 max-w-7xl mx-auto">
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-slate-900">Browse by Category</h2>
            <p className="text-slate-500 mt-2">Find the perfect course in your area of interest</p>
          </div>

          {loadingCategories ? (
            <div className="flex justify-center py-8">
              <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent"></div>
            </div>
          ) : categoriesError ? (
            <div className="text-red-500 bg-red-50 p-4 rounded-lg">{categoriesError}</div>
          ) : categories.length === 0 ? (
            <div className="text-slate-500 italic">No categories available yet.</div>
          ) : (
            <div className="overflow-hidden w-full relative py-4">
              <div className="animate-marquee gap-6 flex">
                {[...categories, ...categories, ...categories, ...categories].map((cat, idx) => (
                  <div key={`${cat.category_id}-${idx}`} className="w-[260px] shrink-0">
                    <CategoryCard
                      categoryId={cat.category_id}
                      categoryName={cat.category_name}
                      description={cat.description}
                      onClick={handleCategoryClick}
                    />
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>

        {/* Explore Courses Section */}
        <section className="py-16 px-4 sm:px-8 max-w-7xl mx-auto border-t border-slate-200 bg-slate-50">
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-slate-900">Explore Courses</h2>
            <p className="text-slate-500 mt-2">Discover our top-rated courses to elevate your skills</p>
          </div>

          {loadingCourses ? (
            <div className="flex justify-center py-12">
              <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent"></div>
            </div>
          ) : coursesError ? (
            <div className="text-red-500 bg-red-50 p-4 rounded-lg">{coursesError}</div>
          ) : courses.length === 0 ? (
            <div className="text-slate-500 bg-white p-8 rounded-xl border border-slate-200 text-center">
              No courses available yet.
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {courses.map((course) => (
                <ExploreCourseCard key={course.course_id} course={course} />
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  );
};

export default Landing;
