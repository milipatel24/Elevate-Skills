import React, { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import Navbar from '@/components/layout/Navbar';
import { certificateService } from '@/services/certificateService';
import { ShieldCheck, ShieldX, Search, Award, Calendar, User, BookOpen, Loader2 } from 'lucide-react';

interface VerificationResult {
  valid: boolean;
  certificate_id: string | null;
  certificate_code: string;
  student_name: string | null;
  course_title: string | null;
  completion_date: string | null;
  issued_at: string | null;
  instructor_name: string | null;
}

const CertificateVerify: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialCode = searchParams.get('code') || '';

  const [code, setCode] = useState(initialCode);
  const [result, setResult] = useState<VerificationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [searched, setSearched] = useState(false);

  const handleVerify = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!code.trim()) return;

    try {
      setLoading(true);
      setError('');
      setResult(null);
      setSearched(true);
      const res = await certificateService.verifyCertificate(code.trim());
      const data = res.data.data || res.data;
      setResult(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to verify certificate. Please check the code and try again.');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return '—';
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'long', day: 'numeric', year: 'numeric'
    });
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col font-sans text-slate-800">
      <Navbar />

      <div className="flex-1 flex items-center justify-center p-4">
        <div className="w-full max-w-lg space-y-8">
          {/* Header */}
          <div className="text-center">
            <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-blue-600 text-white mx-auto mb-4 shadow-sm">
              <ShieldCheck className="h-7 w-7" />
            </div>
            <h1 className="text-2xl font-bold text-slate-900">Verify Certificate</h1>
            <p className="text-sm text-slate-500 mt-2">
              Enter a certificate code to verify its authenticity.
            </p>
          </div>

          {/* Search Form */}
          <form onSubmit={handleVerify} className="flex gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-slate-400" />
              <input
                type="text"
                value={code}
                onChange={(e) => setCode(e.target.value)}
                placeholder="Enter certificate code..."
                className="w-full rounded-xl border border-slate-300 bg-white pl-10 pr-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !code.trim()}
              className="rounded-xl bg-blue-600 px-6 py-3 text-sm font-bold text-white hover:bg-blue-700 transition disabled:opacity-60 shrink-0 flex items-center gap-2"
            >
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                'Verify'
              )}
            </button>
          </form>

          {error && (
            <div className="rounded-xl bg-red-50 border border-red-200 p-4 text-sm text-red-600">
              {error}
            </div>
          )}

          {/* Result */}
          {result && (
            <div className={`rounded-2xl border-2 p-6 shadow-sm ${
              result.valid 
                ? 'border-emerald-200 bg-emerald-50' 
                : 'border-red-200 bg-red-50'
            }`}>
              <div className="text-center mb-6">
                {result.valid ? (
                  <>
                    <ShieldCheck className="h-14 w-14 text-emerald-500 mx-auto mb-3" />
                    <h2 className="text-xl font-bold text-emerald-800">Certificate Verified</h2>
                    <p className="text-sm text-emerald-600 mt-1">This certificate is valid and authentic.</p>
                  </>
                ) : (
                  <>
                    <ShieldX className="h-14 w-14 text-red-500 mx-auto mb-3" />
                    <h2 className="text-xl font-bold text-red-800">Certificate Not Found</h2>
                    <p className="text-sm text-red-600 mt-1">This certificate code is invalid or does not exist.</p>
                  </>
                )}
              </div>

              {result.valid && (
                <div className="space-y-3 border-t border-emerald-200 pt-4">
                  {result.course_title && (
                    <div className="flex items-center gap-3 text-sm">
                      <BookOpen className="h-4 w-4 text-emerald-600 shrink-0" />
                      <div>
                        <p className="text-xs font-semibold text-emerald-700 uppercase">Course</p>
                        <p className="font-bold text-slate-900">{result.course_title}</p>
                      </div>
                    </div>
                  )}
                  {result.student_name && (
                    <div className="flex items-center gap-3 text-sm">
                      <User className="h-4 w-4 text-emerald-600 shrink-0" />
                      <div>
                        <p className="text-xs font-semibold text-emerald-700 uppercase">Student</p>
                        <p className="font-bold text-slate-900">{result.student_name}</p>
                      </div>
                    </div>
                  )}
                  {result.instructor_name && (
                    <div className="flex items-center gap-3 text-sm">
                      <Award className="h-4 w-4 text-emerald-600 shrink-0" />
                      <div>
                        <p className="text-xs font-semibold text-emerald-700 uppercase">Instructor</p>
                        <p className="font-bold text-slate-900">{result.instructor_name}</p>
                      </div>
                    </div>
                  )}
                  <div className="flex items-center gap-3 text-sm">
                    <Calendar className="h-4 w-4 text-emerald-600 shrink-0" />
                    <div>
                      <p className="text-xs font-semibold text-emerald-700 uppercase">Completion Date</p>
                      <p className="font-bold text-slate-900">{formatDate(result.completion_date)}</p>
                    </div>
                  </div>
                  <div className="mt-3 pt-3 border-t border-emerald-200">
                    <p className="text-xs text-emerald-600 font-mono text-center">
                      Certificate Code: {result.certificate_code}
                    </p>
                  </div>
                </div>
              )}
            </div>
          )}

          {searched && !loading && !result && !error && (
            <div className="text-center text-sm text-slate-500">
              No results found for this code.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CertificateVerify;
