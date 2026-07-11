import React from 'react';
import { Link } from 'react-router-dom';
import { Home, HelpCircle, GraduationCap } from 'lucide-react';
import Button from '@/components/ui/Button';
import { ROUTES } from '@/constants/routes';

const NotFound: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans">
      {/* Minimal Header */}
      <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 sm:px-6 lg:px-8">
        <Link to={ROUTES.HOME} className="flex items-center gap-2">
          <GraduationCap className="h-6 w-6 text-blue-600" />
          <span className="text-xl font-bold text-blue-600">Elevate Skills</span>
        </Link>
        <div className="flex gap-6 text-sm font-medium text-slate-600">
          <Link to={ROUTES.HOME} className="hover:text-slate-900 transition-colors">Explore</Link>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex flex-col items-center justify-center p-6 sm:p-12">
        
        {/* Image Container */}
        <div className="relative mb-8 max-w-lg w-full">
          {/* Status Tag */}
          <div className="absolute -top-3 -right-3 z-10 rounded-full bg-red-100 border border-red-200 px-3 py-1 text-xs font-bold text-red-600 shadow-sm flex items-center gap-1.5">
            <div className="h-1.5 w-1.5 rounded-full bg-red-600 animate-pulse"></div>
            Status: 404
          </div>
          
          {/* Tagline */}
          <div className="absolute -bottom-3 -left-3 z-10 rounded-full bg-slate-100 border border-slate-200 px-3 py-1 text-xs font-medium text-slate-600 shadow-sm flex items-center gap-1.5">
            <BookIcon className="h-3.5 w-3.5 text-slate-500" />
            Lost In Knowledge
          </div>

          <div className="overflow-hidden rounded-3xl bg-white p-2 shadow-xl border border-slate-100">
            <img 
              src="https://img.freepik.com/free-vector/page-found-concept-illustration_114360-1869.jpg?size=338&ext=jpg&ga=GA1.1.1413502914.1720051200&semt=sph" 
              alt="404 Page Not Found" 
              className="w-full h-auto rounded-2xl object-cover aspect-square"
            />
          </div>
        </div>

        {/* Text Content */}
        <div className="text-center max-w-md mx-auto mb-10">
          <h1 className="text-4xl sm:text-5xl font-extrabold text-blue-700 tracking-tight mb-4">
            Page Not Found
          </h1>
          <p className="text-slate-600 text-base sm:text-lg leading-relaxed">
            The page you are looking for doesn't exist or has been moved. <br className="hidden sm:block" />
            Let's get you back on track to your learning goals.
          </p>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row items-center gap-4">
          <Link to={ROUTES.HOME}>
            <Button variant="primary" className="flex items-center gap-2 !px-6 !py-3">
              <Home className="h-4 w-4" />
              Back to Home
            </Button>
          </Link>
          
          <Button variant="outlined" className="flex items-center gap-2 !px-6 !py-3 bg-white">
            <HelpCircle className="h-4 w-4" />
            Contact Support
          </Button>
        </div>
      </main>
    </div>
  );
};

// Simple book icon for the "Lost In Knowledge" tag
const BookIcon = ({ className }: { className?: string }) => (
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}>
    <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" />
  </svg>
);

export default NotFound;
