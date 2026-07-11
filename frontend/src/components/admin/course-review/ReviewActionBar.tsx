import React, { useState } from 'react';
import { CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import Button from '@/components/ui/Button';
import ReasonModal from './ReasonModal';
import { adminCoursesService } from '@/services/adminCoursesService';
import { useNavigate } from 'react-router-dom';

interface ReviewActionBarProps {
  courseId: string;
  status: string;
}

const ReviewActionBar: React.FC<ReviewActionBarProps> = ({ courseId, status }) => {
  const navigate = useNavigate();
  const [actionLoading, setActionLoading] = useState(false);
  const [actionModal, setActionModal] = useState<'reject' | 'request-changes' | null>(null);
  const [actionError, setActionError] = useState('');
  const [showApproveConfirm, setShowApproveConfirm] = useState(false);

  // Only render if pending approval
  if (status !== 'pending_approval') {
    return null;
  }

  const handleApprove = async () => {
    try {
      setActionLoading(true);
      await adminCoursesService.approveCourse(courseId);
      navigate('/admin/courses');
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to approve course.');
      setActionLoading(false);
      setShowApproveConfirm(false);
    }
  };

  const handleActionSubmit = async (text: string) => {
    if (!text.trim()) {
      setActionError(`Please provide a ${actionModal === 'reject' ? 'reason' : 'feedback'}.`);
      return;
    }
    
    try {
      setActionLoading(true);
      setActionError('');
      if (actionModal === 'reject') {
        await adminCoursesService.rejectCourse(courseId, text);
      } else {
        await adminCoursesService.requestChanges(courseId, text);
      }
      navigate('/admin/courses');
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Action failed.');
      setActionLoading(false);
    }
  };

  return (
    <>
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-5 shadow-sm sticky top-6">
        <h4 className="font-bold text-amber-900 mb-2 flex items-center gap-2">
          <AlertCircle className="h-5 w-5" />
          Moderation Required
        </h4>
        <p className="text-sm text-amber-700 mb-6">
          This course is awaiting your review. Please evaluate the content before publishing.
        </p>
        
        <div className="space-y-3">
          <Button 
            className="w-full !bg-green-600 hover:!bg-green-700 text-white flex justify-center items-center gap-2"
            onClick={() => setShowApproveConfirm(true)}
          >
            <CheckCircle className="h-4 w-4" />
            Approve Course
          </Button>
          
          <Button 
            variant="outlined"
            className="w-full flex justify-center items-center gap-2"
            onClick={() => { setActionModal('request-changes'); setActionError(''); }}
          >
            <AlertCircle className="h-4 w-4" />
            Request Changes
          </Button>
          
          <Button 
            variant="outlined"
            className="w-full !text-red-600 !border-red-200 hover:!bg-red-50 flex justify-center items-center gap-2"
            onClick={() => { setActionModal('reject'); setActionError(''); }}
          >
            <XCircle className="h-4 w-4" />
            Reject Course
          </Button>
        </div>
      </div>

      {/* Approve Confirm Modal */}
      {showApproveConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-green-100 mb-4">
              <CheckCircle className="h-6 w-6 text-green-600" />
            </div>
            <h3 className="text-lg font-bold text-slate-900 mb-2">Approve Course?</h3>
            <p className="text-sm text-slate-500 mb-6">
              This will publish the course and make it visible to students immediately.
            </p>
            <div className="flex gap-3 w-full">
              <Button 
                variant="outlined" 
                className="flex-1"
                onClick={() => setShowApproveConfirm(false)}
                disabled={actionLoading}
              >
                Cancel
              </Button>
              <Button 
                className="flex-1 !bg-green-600 hover:!bg-green-700 text-white"
                onClick={handleApprove}
                disabled={actionLoading}
              >
                {actionLoading ? 'Approving...' : 'Approve'}
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Reject / Request Changes Modal */}
      <ReasonModal
        isOpen={actionModal !== null}
        title={actionModal === 'reject' ? 'Reject Course' : 'Request Changes'}
        description={actionModal === 'reject' 
          ? 'Please provide a reason for rejecting this course. The instructor will see this.'
          : 'Please explain what changes are needed before this course can be approved.'}
        placeholder={actionModal === 'reject' ? 'Reason for rejection...' : 'Feedback for instructor...'}
        submitLabel="Submit"
        isDestructive={actionModal === 'reject'}
        isLoading={actionLoading}
        error={actionError}
        onClose={() => setActionModal(null)}
        onSubmit={handleActionSubmit}
      />
    </>
  );
};

export default ReviewActionBar;
