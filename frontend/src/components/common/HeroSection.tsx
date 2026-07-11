import React from 'react';
import { Zap, ArrowRight } from 'lucide-react';
import Button from '@/components/ui/Button';
import { ROUTES } from '@/constants/routes';

const HeroSection: React.FC = () => {
  return (
    <section className="relative mx-auto max-w-7xl px-6 py-16 md:py-24">
      <div className="grid gap-12 lg:grid-cols-2 lg:gap-8 items-center">
        {/* Left Column - Text Content */}
        <div className="max-w-2xl">
          <div className="mb-6 inline-flex items-center gap-1.5 rounded-full bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-600">
            <Zap className="h-3.5 w-3.5" fill="currentColor" />
            <span>Next-Gen AI Learning Platform</span>
          </div>
          
          <h1 className="mb-6 text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl lg:text-6xl leading-[1.1]">
            Unlock Your Potential <br className="hidden sm:block" />
            with <span className="text-blue-600">AI-Powered</span> <br className="hidden sm:block" />
            Learning
          </h1>
          
          <p className="mb-8 text-lg text-slate-600 leading-relaxed">
            Experience a personalized education journey tailored to your career goals. Master high-demand skills with our real-time AI tutor and interactive curriculum.
          </p>
          
          <div className="flex flex-wrap items-center gap-4">
            <Button variant="primary" href={ROUTES.REGISTER} className="gap-2">
              Get Started <ArrowRight className="h-4 w-4" />
            </Button>
            <Button variant="outlined" href={ROUTES.STUDENT_EXPLORE}>
              Browse Courses
            </Button>
          </div>
        </div>

        {/* Right Column - Image & Overlay */}
        <div className="relative mx-auto w-full max-w-lg lg:max-w-none rounded-2xl shadow-xl">
          <div className="relative overflow-hidden rounded-2xl bg-slate-100 border border-white/50">
            <img 
              src="https://images.unsplash.com/photo-1516321318423-f06f85e504b3?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80" 
              alt="Student learning with AI" 
              className="h-full w-full object-cover aspect-[4/3] md:aspect-auto md:h-[500px]"
            />
          </div>
        </div>
      </div>
    </section>
  );
};

export default HeroSection;
