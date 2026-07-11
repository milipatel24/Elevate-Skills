import React, { useState, useEffect } from 'react';
import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';
import { Search } from 'lucide-react';

import ExploreFilters from '@/components/common/ExploreFilters';
import type { Category, SubCategory } from '@/components/common/ExploreFilters';
import ExploreCourseCard from '@/components/common/ExploreCourseCard';
import type { ExploreCourse } from '@/components/common/ExploreCourseCard';
import Pagination from '@/components/common/Pagination';

import { useSearchParams } from 'react-router-dom';

const ExploreCourses: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialSearch = searchParams.get('search') || '';

  const [courses, setCourses] = useState<ExploreCourse[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [subCategories, setSubCategories] = useState<SubCategory[]>([]);

  // Filters State
  const [search, setSearch] = useState(initialSearch);
  const [debouncedSearch, setDebouncedSearch] = useState(initialSearch);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedSubCategory, setSelectedSubCategory] = useState('');
  const [selectedLevel, setSelectedLevel] = useState('');
  const [selectedLanguage, setSelectedLanguage] = useState('');

  // Pagination State
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalRecords, setTotalRecords] = useState(0);
  const limit = 12;

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Search Debounce
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(search);
      setPage(1); // Reset page on search change
    }, 500);
    return () => clearTimeout(timer);
  }, [search]);

  // Sync with URL params
  useEffect(() => {
    const urlSearch = searchParams.get('search') || '';
    if (urlSearch !== search) {
      setSearch(urlSearch);
      setDebouncedSearch(urlSearch);
    }
  }, [searchParams]);

  // Reset page when other filters change
  useEffect(() => {
    setPage(1);
  }, [selectedCategory, selectedSubCategory, selectedLevel, selectedLanguage]);

  // Fetch Metadata (Categories and Subcategories)
  useEffect(() => {
    const fetchMetadata = async () => {
      try {
        const catRes = await axiosInstance.get(`${ENDPOINTS.PUBLIC.CATEGORIES}?limit=100`);
        setCategories(catRes.data.data?.items || catRes.data.items || []);

        try {
          const subCatRes = await axiosInstance.get(`${ENDPOINTS.PUBLIC.SUBCATEGORIES}?limit=100`);
          setSubCategories(subCatRes.data.data?.items || subCatRes.data.items || []);
        } catch (e) {
          console.error("Failed to load subcategories", e);
        }
      } catch (e) {
        console.error("Failed to load metadata", e);
      }
    };
    fetchMetadata();
  }, []);

  // Fetch Courses Data
  useEffect(() => {
    const fetchCourses = async () => {
      try {
        setLoading(true);
        setError('');

        const params = new URLSearchParams();
        params.append('page', page.toString());
        params.append('limit', limit.toString());

        if (debouncedSearch) params.append('search', debouncedSearch);
        if (selectedCategory) params.append('category_id', selectedCategory);
        if (selectedSubCategory) params.append('sub_category_id', selectedSubCategory);
        if (selectedLevel) params.append('level', selectedLevel);
        if (selectedLanguage) params.append('language', selectedLanguage);

        const response = await axiosInstance.get(`${ENDPOINTS.PUBLIC.COURSES}?${params.toString()}`);

        const responseData = response.data.data || response.data;
        setCourses(responseData.items || []);
        setTotalPages(responseData.pagination?.total_pages || 1);
        setTotalRecords(responseData.pagination?.total_records || 0);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load courses. Please try again.');
      } finally {
        setLoading(false);
      }
    };

    fetchCourses();
  }, [page, debouncedSearch, selectedCategory, selectedSubCategory, selectedLevel, selectedLanguage]);

  const handleClearFilters = () => {
    setSelectedCategory('');
    setSelectedSubCategory('');
    setSelectedLevel('');
    setSelectedLanguage('');
    setSearch('');
  };

  return (
    <>
      <div className="flex flex-col lg:flex-row gap-8">

        {/* Sidebar Filters */}
        <ExploreFilters
          categories={categories}
          subCategories={subCategories}
          selectedCategory={selectedCategory}
          setSelectedCategory={setSelectedCategory}
          selectedSubCategory={selectedSubCategory}
          setSelectedSubCategory={setSelectedSubCategory}
          selectedLevel={selectedLevel}
          setSelectedLevel={setSelectedLevel}
          selectedLanguage={selectedLanguage}
          setSelectedLanguage={setSelectedLanguage}
          onClearFilters={handleClearFilters}
        />

        {/* Main Content Area */}
        <div className="flex-1 space-y-6">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
            <div>
              <h2 className="text-2xl font-bold text-slate-900">Explore Courses</h2>
              <p className="text-sm text-slate-500">Showing {totalRecords} courses available</p>
            </div>
            <div className="relative w-full md:w-72">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
              <input
                type="text"
                placeholder="Search courses..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full rounded-lg border border-slate-300 pl-10 pr-4 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>
          </div>

          {error && (
            <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
              {error}
            </div>
          )}

          {loading ? (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 xl:grid-cols-3">
              {[1, 2, 3, 4, 5, 6].map((i) => (
                <div key={i} className="h-[340px] animate-pulse rounded-xl border border-slate-100 bg-white shadow-sm flex flex-col overflow-hidden">
                  <div className="h-44 rounded-t-xl bg-slate-200 shrink-0"></div>
                  <div className="space-y-3 p-5 flex-1 flex flex-col">
                    <div className="h-5 w-3/4 rounded bg-slate-200"></div>
                    <div className="h-4 w-full rounded bg-slate-200"></div>
                    <div className="h-4 w-2/3 rounded bg-slate-200 mb-4"></div>

                    <div className="mt-auto h-5 w-1/4 rounded bg-slate-200"></div>
                  </div>
                </div>
              ))}
            </div>
          ) : courses.length === 0 ? (
            <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50 py-20 text-center">
              <Search className="h-12 w-12 text-slate-300 mb-4" />
              <h3 className="mb-1 text-lg font-bold text-slate-900">No courses found</h3>
              <p className="text-sm text-slate-500">Try adjusting your search or filters.</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 xl:grid-cols-3">
              {courses.map((course) => (
                <ExploreCourseCard key={course.course_id} course={course} />
              ))}
            </div>
          )}

          {/* Pagination */}
          {!loading && (
            <Pagination
              page={page}
              totalPages={totalPages}
              onPageChange={setPage}
            />
          )}

        </div>
      </div>
    </>
  );
};

export default ExploreCourses;
