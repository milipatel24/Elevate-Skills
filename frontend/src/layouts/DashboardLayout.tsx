import React from 'react';
import Navbar from '@/components/layout/Navbar';
import { Outlet, useLocation } from 'react-router-dom';

const DashboardLayout: React.FC = () => {
  const location = useLocation();

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 font-sans text-slate-800">
      <Navbar />
      <main className="flex-1 w-full">
        <div
          key={location.pathname}
          className="p-4 sm:p-8 max-w-7xl mx-auto w-full animate-fade-in"
        >
          <Outlet />
        </div>
      </main>
    </div>
  );
};

export default DashboardLayout;
