import React from 'react';
import { CheckCircle, Clock, AlertCircle, XCircle } from 'lucide-react';

interface CourseStatusBarProps {
  status: string;
  publishedAt?: string | null;
  approvedAt?: string | null;
}

const CourseStatusBar: React.FC<CourseStatusBarProps> = ({ status, publishedAt, approvedAt }) => {
  const getStatusBadge = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'published':
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-green-100 px-3 py-1 text-sm font-semibold text-green-700"><CheckCircle className="h-4 w-4" /> Published</span>;
      case 'draft':
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3 py-1 text-sm font-semibold text-slate-700">Draft</span>;
      case 'pending_approval':
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-100 px-3 py-1 text-sm font-semibold text-amber-700"><Clock className="h-4 w-4" /> Pending Approval</span>;
      case 'changes_requested':
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-orange-100 px-3 py-1 text-sm font-semibold text-orange-700"><AlertCircle className="h-4 w-4" /> Changes Requested</span>;
      case 'rejected':
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-red-100 px-3 py-1 text-sm font-semibold text-red-700"><XCircle className="h-4 w-4" /> Rejected</span>;
      case 'pending_update':
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-blue-100 px-3 py-1 text-sm font-semibold text-blue-700">Pending Update</span>;
      default:
        return <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3 py-1 text-sm font-semibold text-slate-700 capitalize">{status?.replace('_', ' ')}</span>;
    }
  };

  const formatDate = (dateString?: string | null) => {
    if (!dateString) return null;
    return new Date(dateString).toLocaleDateString();
  };

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 p-5 shadow-sm">
      <h4 className="font-bold text-slate-800 mb-4">Moderation Status</h4>
      
      <div className="flex flex-col gap-4">
        <div className="flex justify-between items-center">
          <span className="text-sm text-slate-500">Current Status</span>
          {getStatusBadge(status)}
        </div>
        
        {publishedAt && (
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-500">Published At</span>
            <span className="text-sm font-medium text-slate-800">{formatDate(publishedAt)}</span>
          </div>
        )}
        
        {approvedAt && (
          <div className="flex justify-between items-center">
            <span className="text-sm text-slate-500">Approved At</span>
            <span className="text-sm font-medium text-slate-800">{formatDate(approvedAt)}</span>
          </div>
        )}
      </div>
    </div>
  );
};

export default CourseStatusBar;
