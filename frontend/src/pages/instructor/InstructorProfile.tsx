// src/pages/instructor/InstructorProfile.tsx
import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { useInstructorProfile, useUpdateProfile } from '@/hooks/instructor/useInstructorProfile';
import { useToast } from '@/components/common/Toast';
import { getUser } from '@/utils/token';
import {
  Edit2, User, GraduationCap, Briefcase, Clock, FileText,
  Link2, Save, Loader2, CheckCircle
} from 'lucide-react';

interface ProfileFormValues {
  qualification: string;
  expertise: string;
  experience_years: string;
  bio: string;
  linkedin_url: string;
}

const InstructorProfile: React.FC = () => {
  const user = getUser();
  const { showToast } = useToast();
  const { data: profile, isLoading, isError } = useInstructorProfile();
  const updateMutation = useUpdateProfile();

  const [editing, setEditing] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  const { register, handleSubmit, reset } = useForm<ProfileFormValues>({
    defaultValues: {
      qualification: '',
      expertise: '',
      experience_years: '',
      bio: '',
      linkedin_url: '',
    }
  });

  useEffect(() => {
    if (profile) {
      reset({
        qualification: profile.qualification || '',
        expertise: profile.expertise || '',
        experience_years: profile.experience_years?.toString() || '',
        bio: profile.bio || '',
        linkedin_url: profile.linkedin_url || '',
      });
    }
  }, [profile, reset]);

  const onSubmit = (values: ProfileFormValues) => {
    updateMutation.mutate(
      {
        qualification: values.qualification || null,
        expertise: values.expertise || null,
        experience_years: values.experience_years ? Number(values.experience_years) : null,
        bio: values.bio || null,
        linkedin_url: values.linkedin_url || null,
      } as any,
      {
        onSuccess: () => {
          showToast('Profile updated successfully');
          setEditing(false);
          setSaveSuccess(true);
          setTimeout(() => setSaveSuccess(false), 3000);
        },
        onError: () => showToast('Failed to update profile', 'error'),
      }
    );
  };

  if (isLoading) {
    return (
      <>
        <div className="flex items-center justify-center h-96">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        </div>
      </>
    );
  }

  if (isError) {
    return (
      <>
        <div className="max-w-2xl mx-auto py-16 text-center">
          <User className="h-16 w-16 text-slate-300 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-slate-900 mb-2">Profile Error</h2>
          <p className="text-sm text-red-600">Failed to load profile.</p>
        </div>
      </>
    );
  }

  return (
    <>
      <div className="mx-auto pb-10 space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-900">My Profile</h1>
            <p className="text-sm text-slate-500 mt-1">{user?.email || ''}</p>
          </div>
          {!editing && (
            <button
              onClick={() => setEditing(true)}
              className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-5 py-2.5 text-sm font-semibold text-blue-600 hover:bg-slate-50 transition shadow-sm"
            >
              <Edit2 className="h-4 w-4" /> Edit Profile
            </button>
          )}
        </div>

        {saveSuccess && (
          <div className="rounded-lg bg-emerald-50 border border-emerald-200 p-4 text-sm text-emerald-700 flex items-center gap-2">
            <CheckCircle className="h-5 w-5" /> Profile updated successfully!
          </div>
        )}

        {!editing ? (
          // --- VIEW MODE ---
          <div className="space-y-6">
            {/* Banner */}
            <div className="rounded-2xl bg-slate-900 p-8 flex items-center gap-6 shadow-sm relative overflow-hidden">
              <div className="absolute right-0 top-0 w-64 h-64 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/3"></div>

              <div className="h-24 w-24 rounded-full bg-blue-500 flex items-center justify-center text-white text-4xl font-bold border-4 border-white/20 relative z-10 shrink-0 shadow-inner">
                {user?.full_name?.charAt(0)?.toUpperCase() || 'I'}
              </div>
              <div className="relative z-10">
                <h2 className="text-2xl font-bold text-white mb-2">{user?.full_name || 'Instructor'}</h2>
                <div className="inline-flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1 text-xs font-bold text-white uppercase tracking-wider backdrop-blur-sm">
                  <Briefcase className="h-3.5 w-3.5" />
                  {user?.role || 'instructor'}
                </div>
              </div>
            </div>

            {/* Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <GraduationCap className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Qualification</p>
                  <p className="text-sm font-bold text-slate-900">{profile?.qualification || 'Not specified'}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <Briefcase className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Expertise</p>
                  <p className="text-sm font-bold text-slate-900">{profile?.expertise || 'Not specified'}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <Clock className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Experience</p>
                  <p className="text-sm font-bold text-slate-900">
                    {profile?.experience_years != null ? `${profile.experience_years} years` : 'Not specified'}
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <Link2 className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">LinkedIn</p>
                  {profile?.linkedin_url ? (
                    <a href={profile.linkedin_url} target="_blank" rel="noopener noreferrer" className="text-sm font-bold text-blue-600 hover:underline">
                      View Profile
                    </a>
                  ) : (
                    <p className="text-sm font-bold text-slate-900">Not specified</p>
                  )}
                </div>
              </div>

              <div className="md:col-span-2 flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <FileText className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Bio</p>
                  <p className="text-sm font-bold text-slate-900 line-clamp-3">{profile?.bio || 'No bio'}</p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          // --- EDIT MODE ---
          <div className="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
            {/* Banner Inside Edit Card */}
            <div className="bg-slate-900 p-8 flex items-center gap-6 relative overflow-hidden">
              <div className="absolute right-0 top-0 w-64 h-64 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/3"></div>
              <div className="h-20 w-20 rounded-full bg-blue-500 flex items-center justify-center text-white text-3xl font-bold border-4 border-white/20 relative z-10 shrink-0 shadow-inner">
                {user?.full_name?.charAt(0)?.toUpperCase() || 'I'}
              </div>
              <div className="relative z-10">
                <h2 className="text-2xl font-bold text-white mb-2">{user?.full_name || 'Instructor'}</h2>
                <div className="inline-flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1 text-[10px] font-bold text-white uppercase tracking-wider backdrop-blur-sm">
                  <Briefcase className="h-3 w-3" />
                  {user?.role || 'instructor'}
                </div>
              </div>
            </div>

            {/* Form Fields */}
            <form onSubmit={handleSubmit(onSubmit)}>
              <div className="p-8 space-y-6">
                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <GraduationCap className="h-4 w-4 text-blue-600" />
                    Qualification
                  </label>
                  <input
                    type="text"
                    {...register('qualification')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
                    placeholder="e.g. M.Sc. Computer Science"
                  />
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <Briefcase className="h-4 w-4 text-blue-600" />
                    Expertise
                  </label>
                  <input
                    type="text"
                    {...register('expertise')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
                    placeholder="e.g. Machine Learning, Data Science"
                  />
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <Clock className="h-4 w-4 text-blue-600" />
                    Experience (years)
                  </label>
                  <input
                    type="number"
                    min="0"
                    max="60"
                    {...register('experience_years')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
                    placeholder="e.g. 5"
                  />
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <FileText className="h-4 w-4 text-blue-600" />
                    Bio
                  </label>
                  <textarea
                    {...register('bio')}
                    rows={4}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 resize-none bg-white"
                    placeholder="Tell students about yourself…"
                  />
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <Link2 className="h-4 w-4 text-blue-600" />
                    LinkedIn URL
                  </label>
                  <input
                    type="text"
                    {...register('linkedin_url')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
                    placeholder="https://linkedin.com/in/…"
                  />
                </div>
              </div>

              {/* Actions */}
              <div className="p-8 pt-0 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => {
                    setEditing(false);
                    if (profile) {
                      reset({
                        qualification: profile.qualification || '',
                        expertise: profile.expertise || '',
                        experience_years: profile.experience_years?.toString() || '',
                        bio: profile.bio || '',
                        linkedin_url: profile.linkedin_url || '',
                      });
                    }
                  }}
                  className="rounded-lg border border-slate-300 bg-white px-6 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={updateMutation.isPending}
                  className="flex items-center gap-2 rounded-lg bg-blue-700 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-800 transition shadow-sm disabled:opacity-60"
                >
                  {updateMutation.isPending ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Save className="h-4 w-4" />
                  )}
                  Save Changes
                </button>
              </div>
            </form>
          </div>
        )}
      </div>
    </>
  );
};

export default InstructorProfile;
