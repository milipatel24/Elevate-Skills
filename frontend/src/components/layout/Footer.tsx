import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { GraduationCap } from 'lucide-react';
import { ROUTES } from '@/constants/routes';
import { courseService } from '@/services/courseService';

interface Category {
  category_id: string;
  category_name: string;
}

const Footer: React.FC = () => {
  const [categories, setCategories] = useState<Category[]>([]);
  const currentYear = new Date().getFullYear();

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const res = await courseService.getCategories({ status_filter: 'active', limit: '5' });
        const data = res.data.data?.items || res.data.items || [];
        setCategories(data);
      } catch (error) {
        console.error('Failed to fetch categories for footer:', error);
      }
    };

    fetchCategories();
  }, []);

  return (
    <footer className="w-full bg-slate-900 py-12 font-sans text-slate-300">
      <div className="mx-auto max-w-7xl px-4 sm:px-8">
        <div className="grid grid-cols-1 gap-8 md:grid-cols-3 lg:grid-cols-4">
          
          {/* Brand section */}
          <div className="md:col-span-1 lg:col-span-2">
            <Link to={ROUTES.HOME} className="flex items-center gap-2 text-2xl font-bold text-white mb-4 group w-fit">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-white shadow-sm transition-transform group-hover:scale-105">
                <GraduationCap className="h-6 w-6" />
              </div>
              Elevate Skills
            </Link>
            <p className="max-w-xs text-sm text-slate-400">
              Empowering your professional journey with expert-led courses.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-slate-100">
              Quick Links
            </h3>
            <ul className="space-y-2 text-sm">
              <li>
                <Link to={ROUTES.STUDENT_EXPLORE} className="hover:text-blue-400 transition-colors">
                  Explore Courses
                </Link>
              </li>
            </ul>
          </div>

          {/* Categories */}
          <div>
            <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-slate-100">
              Categories
            </h3>
            <ul className="space-y-2 text-sm">
              {categories.map((cat) => (
                <li key={cat.category_id}>
                  <Link 
                    to={`${ROUTES.STUDENT_EXPLORE}?category=${cat.category_id}`} 
                    className="hover:text-blue-400 transition-colors line-clamp-1"
                  >
                    {cat.category_name}
                  </Link>
                </li>
              ))}
              {categories.length === 0 && (
                <li className="text-slate-500 italic">Loading categories...</li>
              )}
            </ul>
          </div>

        </div>

        <div className="mt-12 border-t border-slate-800 pt-8 text-center text-sm text-slate-500">
          <p>&copy; {currentYear} Elevate Skills. All rights reserved.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
