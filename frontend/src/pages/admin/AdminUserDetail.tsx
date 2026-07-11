import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import Button from '@/components/ui/Button';
import { adminUsersService } from '@/services/adminUsersService';
import { ArrowLeft, User, Mail, Phone, Calendar, Shield, Trash2, Power } from 'lucide-react';

interface UserProfile {
  education_level?: string;
  learning_goal?: string;
  preferred_language?: string;
  bio?: string;
  qualification?: string;
  expertise?: string;
  experience_years?: number;
  linkedin_url?: string;
}

interface UserDetail {
  user_id: string;
  full_name: string;
  email: string;
  phone: string | null;
  profile_image: string | null;
  gender: string | null;
  date_of_birth: string | null;
  account_status: string;
  role: string;
  created_at: string;
  updated_at: string;
  profile: UserProfile | null;
}

const AdminUserDetail: React.FC = () => {
  const { userId } = useParams<{ userId: string }>();
  const navigate = useNavigate();
  const [actionLoading, setActionLoading] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [actionError, setActionError] = useState('');

  const { data: user, isLoading: loading, error: queryError, refetch } = useQuery({
    queryKey: ['adminUserDetail', userId],
    queryFn: async () => {
      if (!userId) throw new Error('No user ID provided');
      const response = await adminUsersService.getUserDetail(userId);
      return (response.data.data || response.data) as UserDetail;
    },
    enabled: !!userId
  });

  const error = actionError || (queryError ? (queryError as any).response?.data?.detail || 'Failed to load user details.' : '');

  const handleToggleStatus = async () => {
    if (!userId) return;
    try {
      setActionLoading(true);
      await adminUsersService.toggleStatus(userId);
      await refetch();
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Failed to toggle status.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!userId) return;
    try {
      setActionLoading(true);
      await adminUsersService.deleteUser(userId);
      navigate('/admin/users');
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Failed to delete user.');
      setActionLoading(false);
      setShowDeleteConfirm(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'active':
        return <span className="inline-flex rounded-full bg-green-100 px-3 py-1 text-sm font-semibold text-green-700">Active</span>;
      case 'deactivated':
        return <span className="inline-flex rounded-full bg-red-100 px-3 py-1 text-sm font-semibold text-red-700">Deactivated</span>;
      case 'inactive':
        return <span className="inline-flex rounded-full bg-slate-100 px-3 py-1 text-sm font-semibold text-slate-700">Inactive</span>;
      default:
        return <span className="inline-flex rounded-full bg-slate-100 px-3 py-1 text-sm font-semibold text-slate-700">{status}</span>;
    }
  };

  const getRoleBadge = (role: string) => {
    switch (role?.toLowerCase()) {
      case 'admin':
        return <span className="inline-flex rounded-full bg-purple-100 px-3 py-1 text-sm font-semibold text-purple-700">Admin</span>;
      case 'instructor':
        return <span className="inline-flex rounded-full bg-blue-100 px-3 py-1 text-sm font-semibold text-blue-700">Instructor</span>;
      case 'student':
        return <span className="inline-flex rounded-full bg-indigo-100 px-3 py-1 text-sm font-semibold text-indigo-700">Student</span>;
      default:
        return <span className="inline-flex rounded-full bg-slate-100 px-3 py-1 text-sm font-semibold text-slate-700 capitalize">{role}</span>;
    }
  };

  if (loading) {
    return (
      
        <div className="flex justify-center items-center h-64">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-blue-600 border-t-transparent"></div>
        </div>
      
    );
  }

  if (!user && !loading) {
    return (
      
        <div className="flex flex-col items-center justify-center h-64 gap-4">
          <p className="text-slate-500">User not found.</p>
          <Button onClick={() => navigate('/admin/users')}>Back to Users</Button>
        </div>
      
    );
  }

  return (
    <>
      <div className="space-y-6 pb-10">

        {/* Header */}
      <div className="flex items-center gap-4 mb-2">
        <button
          onClick={() => navigate('/admin/users')}
          className="flex items-center justify-center h-10 w-10 rounded-full border border-slate-200 bg-white text-slate-500 hover:bg-slate-50 transition"
        >
          <ArrowLeft className="h-5 w-5" />
        </button>
        <div>
          <h2 className="text-2xl font-bold text-slate-900">User Details</h2>
          <p className="text-slate-500">Manage user account and profile.</p>
        </div>
      </div>

      {error && (
        <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* Main User Card */}
        <div className="lg:col-span-1 space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm flex flex-col items-center text-center">
            <div className="h-24 w-24 rounded-full bg-slate-100 overflow-hidden mb-4 border-4 border-white shadow-sm flex items-center justify-center">
              {user?.profile_image ? (
                <img src={user.profile_image} alt={user.full_name} className="h-full w-full object-cover" />
              ) : (
                <User className="h-10 w-10 text-slate-400" />
              )}
            </div>
            <h3 className="text-xl font-bold text-slate-900">{user?.full_name}</h3>
            <p className="text-sm text-slate-500 mb-4">{user?.email}</p>

            <div className="flex flex-wrap gap-2 justify-center mb-6">
              {getRoleBadge(user?.role || '')}
              {getStatusBadge(user?.account_status || '')}
            </div>

            <div className="w-full space-y-3">
              <Button
                className="w-full flex items-center justify-center gap-2"
                onClick={handleToggleStatus}
                disabled={actionLoading}
                variant={user?.account_status === 'active' ? 'outlined' : 'primary'}
              >
                <Power className="h-4 w-4" />
                {user?.account_status === 'active' ? 'Deactivate Account' : 'Activate Account'}
              </Button>

              <Button
                className="w-full flex items-center justify-center gap-2 !bg-red-50 !text-red-600 !border-red-200 hover:!bg-red-100"
                variant="outlined"
                onClick={() => setShowDeleteConfirm(true)}
                disabled={actionLoading}
              >
                <Trash2 className="h-4 w-4" />
                Delete User
              </Button>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
            <div className="border-b border-slate-200 p-4 bg-slate-50">
              <h4 className="font-bold text-slate-800">Account Information</h4>
            </div>
            <div className="p-4 space-y-4">
              <div className="flex items-start gap-3">
                <Mail className="h-5 w-5 text-slate-400 mt-0.5" />
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Email Address</p>
                  <p className="text-sm text-slate-800">{user?.email}</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <Phone className="h-5 w-5 text-slate-400 mt-0.5" />
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Phone Number</p>
                  <p className="text-sm text-slate-800">{user?.phone || 'Not provided'}</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <Calendar className="h-5 w-5 text-slate-400 mt-0.5" />
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Joined Date</p>
                  <p className="text-sm text-slate-800">{new Date(user?.created_at || '').toLocaleDateString()}</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <Shield className="h-5 w-5 text-slate-400 mt-0.5" />
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">User ID</p>
                  <p className="text-xs text-slate-800 break-all">{user?.user_id}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Profile Details */}
        <div className="lg:col-span-2 space-y-6">
          {user?.role === 'student' && user.profile && (
            <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
              <div className="border-b border-slate-200 p-5 bg-slate-50">
                <h4 className="font-bold text-slate-800 text-lg">Student Profile</h4>
              </div>
              <div className="p-5 grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Education Level</p>
                  <p className="text-sm text-slate-800">{user.profile.education_level || 'Not specified'}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Learning Goal</p>
                  <p className="text-sm text-slate-800 capitalize">{user.profile.learning_goal?.replace('_', ' ') || 'Not specified'}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Preferred Language</p>
                  <p className="text-sm text-slate-800">{user.profile.preferred_language || 'Not specified'}</p>
                </div>
                <div className="md:col-span-2">
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Bio</p>
                  <p className="text-sm text-slate-800">{user.profile.bio || 'No bio provided'}</p>
                </div>
              </div>
            </div>
          )}

          {user?.role === 'instructor' && user.profile && (
            <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
              <div className="border-b border-slate-200 p-5 bg-slate-50">
                <h4 className="font-bold text-slate-800 text-lg">Instructor Profile</h4>
              </div>
              <div className="p-5 grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Qualification</p>
                  <p className="text-sm text-slate-800">{user.profile.qualification || 'Not specified'}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Expertise</p>
                  <p className="text-sm text-slate-800">{user.profile.expertise || 'Not specified'}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Years of Experience</p>
                  <p className="text-sm text-slate-800">{user.profile.experience_years !== undefined ? `${user.profile.experience_years} years` : 'Not specified'}</p>
                </div>
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">LinkedIn</p>
                  {user.profile.linkedin_url ? (
                    <a href={user.profile.linkedin_url} target="_blank" rel="noopener noreferrer" className="text-sm text-blue-600 hover:underline">
                      View Profile
                    </a>
                  ) : (
                    <p className="text-sm text-slate-800">Not specified</p>
                  )}
                </div>
                <div className="md:col-span-2">
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Bio</p>
                  <p className="text-sm text-slate-800">{user.profile.bio || 'No bio provided'}</p>
                </div>
              </div>
            </div>
          )}

          {user?.role === 'admin' && (
            <div className="rounded-xl border border-slate-200 bg-white shadow-sm p-8 text-center">
              <Shield className="h-12 w-12 text-slate-300 mx-auto mb-3" />
              <h4 className="font-bold text-slate-700">Administrator Account</h4>
              <p className="text-sm text-slate-500 mt-2 max-w-md mx-auto">
                This user has administrative privileges. Admins do not have public profiles.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>

      {/* Delete Confirmation Modal */ }
  {
    showDeleteConfirm && (
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4">
        <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-red-100 mb-4">
            <Trash2 className="h-6 w-6 text-red-600" />
          </div>
          <h3 className="text-lg font-bold text-slate-900 mb-2">Delete User Account</h3>
          <p className="text-sm text-slate-500 mb-6">
            Are you sure you want to delete <strong>{user?.full_name}</strong>? This action cannot be undone and will permanently remove their data from the platform.
          </p>
          <div className="flex gap-3 w-full">
            <Button
              variant="outlined"
              className="flex-1"
              onClick={() => setShowDeleteConfirm(false)}
              disabled={actionLoading}
            >
              Cancel
            </Button>
            <Button
              className="flex-1 !bg-red-600 hover:!bg-red-700 text-white"
              onClick={handleDelete}
              disabled={actionLoading}
            >
              {actionLoading ? 'Deleting...' : 'Delete User'}
            </Button>
          </div>
        </div>
      </div>
    )
  }
    </>
  );
};

export default AdminUserDetail;
