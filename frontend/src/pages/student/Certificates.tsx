import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { certificateService } from '@/services/certificateService';
import { Award, Download, Calendar, User, BookOpen, Loader2 } from 'lucide-react';

interface Certificate {
  certificate_id: string;
  enrollment_id: string;
  student_id: string;
  course_id: string;
  certificate_code: string;
  issued_at: string | null;
  student_name: string;
  course_title: string;
  completion_date: string | null;
  instructor_name: string | null;
}

const Certificates: React.FC = () => {
  const navigate = useNavigate();
  const [certificates, setCertificates] = useState<Certificate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [downloading, setDownloading] = useState<string | null>(null);

  useEffect(() => {
    const fetchCertificates = async () => {
      try {
        setLoading(true);
        setError('');
        const res = await certificateService.getMyCertificates();
        setCertificates(res.data.data?.certificates || []);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load certificates.');
      } finally {
        setLoading(false);
      }
    };

    fetchCertificates();
  }, []);

  const handleDownload = async (certId: string, courseTitle: string) => {
    try {
      setDownloading(certId);
      const res = await certificateService.downloadCertificate(certId);
      // Create download link from blob
      const blob = new Blob([res.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `certificate-${courseTitle.replace(/\s+/g, '-').toLowerCase()}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch {
      alert('Failed to download certificate. Please try again.');
    } finally {
      setDownloading(null);
    }
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return '—';
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'long', day: 'numeric', year: 'numeric'
    });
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

  return (
    <>
      <div className="mx-auto pb-10 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">My Certificates</h1>
          <p className="text-sm text-slate-500 mt-1">
            {certificates.length} certificate{certificates.length !== 1 ? 's' : ''} earned
          </p>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">{error}</div>
        )}

        {certificates.length === 0 ? (
          <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white py-16 text-center shadow-sm">
            <Award className="h-16 w-16 text-slate-300 mb-4" />
            <h3 className="text-lg font-bold text-slate-900 mb-2">No Certificates Yet</h3>
            <p className="text-sm text-slate-500 max-w-sm mb-6">
              Complete courses and pass quizzes to earn your certificates.
            </p>
            <button
              onClick={() => navigate('/student/courses')}
              className="rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition"
            >
              Go to My Courses
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {certificates.map((cert) => (
              <div
                key={cert.certificate_id}
                className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm hover:shadow-md transition"
              >
                <div className="flex flex-col sm:flex-row items-start justify-between gap-4">
                  <div className="flex items-start gap-4 flex-1">
                    <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-amber-100 text-amber-600">
                      <Award className="h-6 w-6" />
                    </div>
                    <div className="min-w-0">
                      <h3 className="text-base font-bold text-slate-900">{cert.course_title}</h3>
                      <div className="mt-2 space-y-1 text-xs text-slate-500">
                        <p className="flex items-center gap-1.5">
                          <User className="h-3 w-3" /> {cert.student_name}
                        </p>
                        {cert.instructor_name && (
                          <p className="flex items-center gap-1.5">
                            <BookOpen className="h-3 w-3" /> Instructor: {cert.instructor_name}
                          </p>
                        )}
                        <p className="flex items-center gap-1.5">
                          <Calendar className="h-3 w-3" /> Completed: {formatDate(cert.completion_date)}
                        </p>
                        <p className="flex items-center gap-1.5">
                          <Calendar className="h-3 w-3" /> Issued: {formatDate(cert.issued_at)}
                        </p>
                      </div>
                      <p className="mt-2 text-xs text-slate-400 font-mono">
                        Code: {cert.certificate_code}
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={() => handleDownload(cert.certificate_id, cert.course_title)}
                    disabled={downloading === cert.certificate_id}
                    className="flex items-center gap-2 rounded-lg border border-blue-200 bg-blue-50 px-4 py-2.5 text-sm font-semibold text-blue-700 hover:bg-blue-100 transition disabled:opacity-60 shrink-0"
                  >
                    {downloading === cert.certificate_id ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Download className="h-4 w-4" />
                    )}
                    Download PDF
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </>
  );
};

export default Certificates;
