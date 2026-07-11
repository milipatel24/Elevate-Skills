// src/pages/instructor/CourseCreate.tsx
import React from 'react';
import CourseForm from './CourseForm';

const CourseCreate: React.FC = () => {
  return (
    <>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-slate-900">Create New Course</h1>
        <CourseForm />
      </div>
    </>
  );
};

export default CourseCreate;
