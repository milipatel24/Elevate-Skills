import React, { useState, useEffect, useRef } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';

import Button from '@/components/ui/Button';
import { getUser, removeToken, removeUser, getRefreshToken, removeRefreshToken } from '@/utils/token';
import axiosInstance from '@/api/axios';
import { ROUTES } from '@/constants/routes';
import { LogOut, User as UserIcon, GraduationCap } from 'lucide-react';

const Navbar: React.FC = () => {
  const [user, setUser] = useState<{ full_name: string; email: string; role: string } | null>(() => getUser());
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLogout = async () => {
    const refreshToken = getRefreshToken();
    if (refreshToken) {
      try {
        await axiosInstance.post('/api/v1/auth/logout', { refresh_token: refreshToken });
      } catch (err) {
        console.error('Logout revocation failed', err);
      }
    }
    removeToken();
    removeRefreshToken();
    removeUser();
    setUser(null);
    setIsDropdownOpen(false);
    navigate(ROUTES.HOME);
  };

  const getInitials = (name: string) => {
    return name
      .split(' ')
      .map((n) => n[0])
      .join('')
      .substring(0, 2)
      .toUpperCase();
  };

  const getDashboardRoute = (role: string) => {
    if (role === 'admin') return ROUTES.ADMIN_DASHBOARD;
    if (role === 'instructor') return ROUTES.INSTRUCTOR_DASHBOARD;
    return ROUTES.STUDENT_DASHBOARD;
  };

  const getNavLinks = () => {
    if (!user) {
      return location.pathname === ROUTES.HOME
        ? []
        : [{ name: 'Explore Courses', path: ROUTES.STUDENT_EXPLORE }];
    }

    if (user.role === 'admin') {
      return [
        { name: 'Dashboard', path: ROUTES.ADMIN_DASHBOARD },
        { name: 'Users', path: '/admin/users' },
        { name: 'Courses', path: '/admin/courses' },
        { name: 'Categories & Subcategories', path: '/admin/categories' },
      ];
    }

    if (user.role === 'instructor') {
      return [
        { name: 'Dashboard', path: ROUTES.INSTRUCTOR_DASHBOARD },
        { name: 'My Courses', path: ROUTES.INSTRUCTOR_COURSES },
      ];
    }

    return [
      { name: 'Dashboard', path: ROUTES.STUDENT_DASHBOARD },
      { name: 'Explore', path: ROUTES.STUDENT_EXPLORE },
      { name: 'My Courses', path: '/student/courses' },
      { name: 'Certificates', path: '/student/certificates' },
    ];
  };

  return (
    <nav className="sticky top-0 z-50 border-b border-slate-200 bg-white/80 backdrop-blur-md">
      <div className="mx-auto flex h-16 w-full max-w-7xl items-center px-4 sm:px-8">

        {/* Logo - Left */}
        <div className="flex w-1/4 items-center">
          <Link to={user ? getDashboardRoute(user.role) : '/'} className="text-xl font-bold text-slate-900 flex items-center gap-2 group">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600 text-white shadow-sm transition-transform group-hover:scale-105">
              <GraduationCap className="h-5 w-5" />
            </div>
            Elevate Skills
          </Link>
        </div>

        {/* Nav Links - Center */}
        <div className="hidden md:flex flex-1 items-center justify-center gap-12 text-sm font-medium text-slate-600">
          {getNavLinks().map((link) => {
            const isDashboardRoot = link.path === ROUTES.STUDENT_DASHBOARD || link.path === ROUTES.INSTRUCTOR_DASHBOARD || link.path === ROUTES.ADMIN_DASHBOARD;
            const isActive = location.pathname === link.path || (!isDashboardRoot && link.path !== '#' && location.pathname.startsWith(link.path));

            return (
              <Link
                key={link.name}
                to={link.path}
                className={`relative transition-colors ${isActive ? 'text-blue-600 font-semibold' : 'hover:text-slate-900'}`}
              >
                {link.name}
                {isActive && (
                  <span className="absolute -bottom-[21px] left-0 h-0.5 w-full bg-blue-600"></span>
                )}
              </Link>
            );
          })}
        </div>

        {/* Profile - Right */}
        <div className="flex w-1/4 items-center justify-end gap-4">
          {user ? (
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                className="flex items-center gap-2 group cursor-pointer focus:outline-none rounded-full p-1 hover:bg-slate-50 transition-colors"
              >
                <div className="flex h-9 w-9 items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-blue-700 transition-colors group-hover:bg-blue-200">
                  {getInitials(user.full_name || user.email)}
                </div>
                <span className="text-sm font-medium text-slate-700 hidden sm:inline-block group-hover:text-slate-900">
                  {user.full_name || 'My Profile'}
                </span>
              </button>

              {isDropdownOpen && (
                <div className="absolute right-0 mt-2 w-48 rounded-xl bg-white shadow-lg border border-slate-100 py-1 z-50 overflow-hidden">
                  <Link
                    to={`/${user.role}/profile`}
                    onClick={() => setIsDropdownOpen(false)}
                    className="flex items-center gap-3 px-4 py-2.5 text-sm text-slate-700 hover:bg-slate-50 transition-colors"
                  >
                    <UserIcon className="h-4 w-4 text-slate-400" />
                    My Profile
                  </Link>
                  <div className="h-px w-full bg-slate-100 my-1"></div>
                  <button
                    onClick={handleLogout}
                    className="flex w-full items-center gap-3 px-4 py-2.5 text-sm text-red-600 hover:bg-red-50 transition-colors text-left"
                  >
                    <LogOut className="h-4 w-4 text-red-500" />
                    Logout
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="flex items-center gap-3">
              <Button variant="secondary" href={ROUTES.LOGIN} className="!px-4 !py-2">
                Log in
              </Button>
              <Button variant="primary" href={ROUTES.REGISTER} className="!px-4 !py-2">
                Sign up
              </Button>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
