import React from 'react';
import { getUser } from '@/utils/token';
import { Shield, Mail, Briefcase, Fingerprint } from 'lucide-react';

const AdminProfile: React.FC = () => {
  const user = getUser();

  return (
    
      <div className="mx-auto pb-10 space-y-8">

        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">My Profile</h1>
            <p className="text-sm text-slate-500 mt-1">{user?.email || 'admin@example.com'}</p>
          </div>
        </div>

        <div className="space-y-6">
          {/* Banner */}
          <div className="rounded-2xl bg-slate-900 p-8 flex items-center gap-6 shadow-sm relative overflow-hidden">
            <div className="absolute right-0 top-0 w-64 h-64 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/3"></div>

            <div className="h-24 w-24 rounded-full bg-purple-500 flex items-center justify-center text-white text-4xl font-bold border-4 border-white/20 relative z-10 shrink-0 shadow-inner overflow-hidden">
              {user?.profile_image ? (
                <img src={user.profile_image} alt={user.full_name} className="h-full w-full object-cover" />
              ) : (
                user?.full_name?.charAt(0)?.toUpperCase() || 'A'
              )}
            </div>
            <div className="relative z-10">
              <h2 className="text-2xl font-bold text-white mb-2">{user?.full_name || 'System Admin'}</h2>
              <div className="inline-flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1 text-xs font-bold text-white uppercase tracking-wider backdrop-blur-sm">
                <Shield className="h-3.5 w-3.5" />
                {user?.role || 'admin'}
              </div>
            </div>
          </div>

          {/* Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-purple-50 text-purple-600 shrink-0">
                <Briefcase className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs font-bold text-slate-500 mb-0.5">Role</p>
                <p className="text-sm font-bold text-slate-900 capitalize">{user?.role || 'System Administrator'}</p>
              </div>
            </div>

            <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-purple-50 text-purple-600 shrink-0">
                <Mail className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs font-bold text-slate-500 mb-0.5">Email Address</p>
                <p className="text-sm font-bold text-slate-900">{user?.email || 'Not provided'}</p>
              </div>
            </div>

            <div className="md:col-span-2 flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-purple-50 text-purple-600 shrink-0">
                <Fingerprint className="h-6 w-6" />
              </div>
              <div>
                <p className="text-xs font-bold text-slate-500 mb-0.5">Account ID</p>
                <p className="text-sm font-bold text-slate-900 break-all">{user?.user_id || 'N/A'}</p>
              </div>
            </div>
          </div>

          {/* Note Card */}
          <div className="rounded-2xl border border-purple-100 bg-purple-50 p-6 shadow-sm flex gap-4 mt-8">
            <Shield className="h-6 w-6 text-purple-600 shrink-0" />
            <div>
              <h4 className="font-bold text-purple-900 mb-1">Administrator Privileges</h4>
              <p className="text-sm text-purple-800/80 leading-relaxed">
                As an administrator, you have full access to moderate courses, manage users, and configure taxonomy. Please note that administrative profiles are private and not visible to students or instructors on the platform.
              </p>
            </div>
          </div>

        </div>
      </div>
    
  );
};

export default AdminProfile;
