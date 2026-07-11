// src/pages/instructor/CourseEdit.tsx
import React from 'react';
import { useParams } from 'react-router-dom';
import Tabs from '@/components/common/Tabs';
import CourseForm from './CourseForm';
import CurriculumBuilder from './CurriculumBuilder';
import QuizBuilder from './QuizBuilder';
import CourseDocuments from './CourseDocuments';
import { FileText, ListTree, HelpCircle, FolderOpen } from 'lucide-react';

const CourseEdit: React.FC = () => {
  const { id } = useParams<{ id: string }>();

  if (!id) return null;

  const tabs = [
    { id: 'details', label: 'Details', icon: <FileText className="h-4 w-4" />, content: <CourseForm courseId={id} /> },
    { id: 'curriculum', label: 'Curriculum', icon: <ListTree className="h-4 w-4" />, content: <CurriculumBuilder courseId={id} /> },
    { id: 'quiz', label: 'Quiz', icon: <HelpCircle className="h-4 w-4" />, content: <QuizBuilder courseId={id} /> },
    { id: 'documents', label: 'Documents', icon: <FolderOpen className="h-4 w-4" />, content: <CourseDocuments courseId={id} /> },
  ];

  return (
    <>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold text-slate-900">Edit Course</h1>
        <Tabs tabs={tabs} defaultTab="details" />
      </div>
    </>
  );
};

export default CourseEdit;
