import React, { useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { profileService } from '@/services/profileService';
import { getUser } from '@/utils/token';
import { Edit2, User, GraduationCap, Target, Globe, FileText, Save, Loader2, CheckCircle, Briefcase } from 'lucide-react';

interface StudentProfile {
  student_profile_id: string;
  user_id: string;
  education_level: string | null;
  learning_goal: string | null;
  preferred_language: string | null;
  bio: string | null;
}

interface ProfileFormValues {
  education_level: string;
  learning_goal: string;
  preferred_language: string;
  bio: string;
}

const StudentProfile: React.FC = () => {
  const user = getUser();
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Edit mode
  const [editing, setEditing] = useState(false);
  const { register, handleSubmit, reset } = useForm<ProfileFormValues>({
    defaultValues: {
      education_level: '',
      learning_goal: '',
      preferred_language: '',
      bio: '',
    }
  });
  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [saveError, setSaveError] = useState('');

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        setLoading(true);
        setError('');
        const res = await profileService.getStudentProfile();
        const data = res.data.data || res.data;
        setProfile(data);
        reset({
          education_level: data.education_level || '',
          learning_goal: data.learning_goal || '',
          preferred_language: data.preferred_language || '',
          bio: data.bio || '',
        });
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load profile.');
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  const onSubmit = async (data: ProfileFormValues) => {
    try {
      setSaving(true);
      setSaveError('');
      setSaveSuccess(false);

      // Only send non-empty fields
      const payload: Record<string, string> = {};
      if (data.education_level.trim()) payload.education_level = data.education_level.trim();
      if (data.learning_goal.trim()) payload.learning_goal = data.learning_goal.trim();
      if (data.preferred_language.trim()) payload.preferred_language = data.preferred_language.trim();
      if (data.bio.trim()) payload.bio = data.bio.trim();

      const res = await profileService.updateStudentProfile(payload);
      const responseData = res.data.data || res.data;
      setProfile(responseData);
      setEditing(false);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err: any) {
      setSaveError(err.response?.data?.detail || 'Failed to update profile.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <>
        <div className="flex items-center justify-center h-96">
          <div className="h-12 w-12 animate-spin rounded-full border-4 border-blue-600 border-t-transparent" />
        </div>
      </>
    );
  }

  if (error) {
    return (
      <>
        <div className="max-w-2xl mx-auto py-16 text-center">
          <User className="h-16 w-16 text-slate-300 mx-auto mb-4" />
          <h2 className="text-xl font-bold text-slate-900 mb-2">Profile Error</h2>
          <p className="text-sm text-red-600">{error}</p>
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

        {saveError && (
          <div className="rounded-lg bg-red-50 border border-red-200 p-4 text-sm text-red-600">
            {saveError}
          </div>
        )}

        {!editing ? (
          // --- VIEW MODE ---
          <div className="space-y-6">
            {/* Banner */}
            <div className="rounded-2xl bg-slate-900 p-8 flex items-center gap-6 shadow-sm relative overflow-hidden">
              <div className="absolute right-0 top-0 w-64 h-64 bg-white/10 rounded-full -translate-y-1/2 translate-x-1/3"></div>

              <div className="h-24 w-24 rounded-full bg-blue-500 flex items-center justify-center text-white text-4xl font-bold border-4 border-white/20 relative z-10 shrink-0 shadow-inner">
                {user?.full_name?.charAt(0)?.toUpperCase() || 'S'}
              </div>
              <div className="relative z-10">
                <h2 className="text-2xl font-bold text-white mb-2">{user?.full_name || 'Student Name'}</h2>
                <div className="inline-flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1 text-xs font-bold text-white uppercase tracking-wider backdrop-blur-sm">
                  <Briefcase className="h-3.5 w-3.5" />
                  {user?.role || 'student'}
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
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Education Level</p>
                  <p className="text-sm font-bold text-slate-900">{profile?.education_level || 'Not specified'}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <Target className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Learning Goal</p>
                  <p className="text-sm font-bold text-slate-900">{profile?.learning_goal || 'Not specified'}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <Globe className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Preferred Language</p>
                  <p className="text-sm font-bold text-slate-900">{profile?.preferred_language || 'Not specified'}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-white p-5 shadow-sm">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-blue-50 text-blue-600 shrink-0">
                  <FileText className="h-6 w-6" />
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-500 mb-0.5">Bio</p>
                  <p className="text-sm font-bold text-slate-900 line-clamp-2">{profile?.bio || 'No bio'}</p>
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
                {user?.full_name?.charAt(0)?.toUpperCase() || 'S'}
              </div>
              <div className="relative z-10">
                <h2 className="text-2xl font-bold text-white mb-2">{user?.full_name || 'Student Name'}</h2>
                <div className="inline-flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1 text-[10px] font-bold text-white uppercase tracking-wider backdrop-blur-sm">
                  <Briefcase className="h-3 w-3" />
                  {user?.role || 'student'}
                </div>
              </div>
            </div>

            {/* Form Fields */}
            <form onSubmit={handleSubmit(onSubmit)}>
              <div className="p-8 space-y-6">
                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <GraduationCap className="h-4 w-4 text-blue-600" />
                    Education Level
                  </label>
                  <input
                    type="text"
                    {...register('education_level')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
                    placeholder="e.g. Bachelors"
                  />
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <Target className="h-4 w-4 text-blue-600" />
                    Learning Goal
                  </label>
                  <input
                    type="text"
                    {...register('learning_goal')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white"
                    placeholder="e.g. Become AI developer"
                  />
                </div>

                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm font-bold text-slate-800">
                    <Globe className="h-4 w-4 text-blue-600" />
                    Preferred Language
                  </label>
                  <select
                    {...register('preferred_language')}
                    className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 bg-white appearance-none"
                    style={{ backgroundImage: `url("data:image/svg+xml;charset=US-ASCII,%3Csvg%20xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20width%3D%22292.4%22%20height%3D%22292.4%22%3E%3Cpath%20fill%3D%22%2364748B%22%20d%3D%22M287%2069.4a17.6%2017.6%200%200%200-13-5.4H18.4c-5%200-9.3%201.8-12.9%205.4A17.6%2017.6%200%200%200%200%2082.2c0%205%201.8%209.3%205.4%2012.9l128%20127.9c3.6%203.6%207.8%205.4%2012.8%205.4s9.2-1.8%2012.8-5.4L287%2095c3.5-3.5%205.4-7.8%205.4-12.8%200-5-1.9-9.2-5.5-12.8z%22%2F%3E%3C%2Fsvg%3E")`, backgroundRepeat: 'no-repeat', backgroundPosition: 'right 1rem center', backgroundSize: '0.65em auto' }}
                  >
                    <option value="">Select a language</option>
                    <option value="English">English</option>
                    <option value="Spanish">Spanish</option>
                    <option value="French">French</option>
                    <option value="German">German</option>
                    <option value="Hindi">Hindi</option>
                    <option value="Other">Other</option>
                  </select>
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
                    placeholder="No bio"
                  />
                </div>
              </div>

              {/* Actions */}
              <div className="p-8 pt-0 flex items-center justify-end gap-3">
                <button
                  type="button"
                  onClick={() => {
                    setEditing(false);
                    setSaveError('');
                    if (profile) {
                      reset({
                        education_level: profile.education_level || '',
                        learning_goal: profile.learning_goal || '',
                        preferred_language: profile.preferred_language || '',
                        bio: profile.bio || '',
                      });
                    }
                  }}
                  className="rounded-lg border border-slate-300 bg-white px-6 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="flex items-center gap-2 rounded-lg bg-blue-700 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-800 transition shadow-sm disabled:opacity-60"
                >
                  {saving ? (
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

export default StudentProfile;
