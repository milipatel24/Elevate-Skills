// src/pages/instructor/CourseDocuments.tsx
import React, { useState } from 'react';
import { useCourseDocuments, useUploadDocuments, useDeleteDocument } from '@/hooks/instructor/useCourseDocuments';
import FileUpload from '@/components/common/FileUpload';
import StatusBadge from '@/components/common/StatusBadge';
import Card from '@/components/common/Card';
import Spinner from '@/components/common/Spinner';
import ConfirmDialog from '@/components/common/ConfirmDialog';
import Button from '@/components/ui/Button';
import { useToast } from '@/components/common/Toast';
import { Trash2, FileText, Download } from 'lucide-react';
import type { CourseDocument } from '@/api/instructor';

const statusMap: Record<string, any> = {
  pending: 'pending_approval',
  processing: 'info',
  ready: 'success',
  failed: 'error',
};

interface Props { courseId: string; }

const CourseDocuments: React.FC<Props> = ({ courseId }) => {
  const { showToast } = useToast();
  const { data, isLoading } = useCourseDocuments(courseId);
  const uploadMutation = useUploadDocuments(courseId);
  const deleteMutation = useDeleteDocument(courseId);
  const [files, setFiles] = useState<File[]>([]);
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);

  const documents: CourseDocument[] = React.useMemo(() => {
    const map = new Map<string, CourseDocument>();
    (data?.items || []).forEach((d: CourseDocument) => map.set(d.document_id, d));
    return Array.from(map.values());
  }, [data]);

  const handleUpload = () => {
    if (files.length === 0) return;
    uploadMutation.mutate(files, {
      onSuccess: () => { setFiles([]); showToast('Documents uploaded'); },
      onError: () => showToast('Upload failed', 'error'),
    });
  };

  if (isLoading) return <Spinner size="lg" label="Loading documents…" className="py-16" />;

  return (
    <div className="space-y-6">
      <h2 className="text-lg font-semibold text-slate-900">Course Documents</h2>

      {/* Upload */}
      <Card>
        <FileUpload label="Upload PDFs" accept=".pdf" multiple value={files} onChange={setFiles} maxSizeMB={10} />
        {files.length > 0 && (
          <div className="mt-3 flex justify-end">
            <Button variant="primary" onClick={handleUpload} disabled={uploadMutation.isPending}>
              {uploadMutation.isPending ? 'Uploading…' : `Upload ${files.length} file${files.length > 1 ? 's' : ''}`}
            </Button>
          </div>
        )}
      </Card>

      {/* Document list */}
      {documents.length === 0 ? (
        <Card className="py-8 text-center"><p className="text-slate-500">No documents uploaded yet.</p></Card>
      ) : (
        <div className="space-y-2">
          {documents.map((doc) => (
            <div key={doc.document_id} className="flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-4 py-3">
              <FileText className="h-5 w-5 shrink-0 text-slate-400" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-slate-800 truncate">{doc.file_name}</p>
                {doc.file_size_kb && <p className="text-xs text-slate-400">{(doc.file_size_kb / 1024).toFixed(1)} MB</p>}
              </div>
              <StatusBadge status={statusMap[doc.processing_status] || 'info'} label={doc.processing_status} />
              {doc.file_url && (
                <a href={doc.file_url} target="_blank" rel="noopener noreferrer" className="text-slate-400 hover:text-blue-600">
                  <Download className="h-4 w-4" />
                </a>
              )}
              <button type="button" onClick={() => setDeleteTarget(doc.document_id)} className="text-slate-400 hover:text-red-500">
                <Trash2 className="h-4 w-4" />
              </button>
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog isOpen={!!deleteTarget} onClose={() => setDeleteTarget(null)} onConfirm={() => { deleteMutation.mutate(deleteTarget!, { onSuccess: () => showToast('Document deleted') }); setDeleteTarget(null); }} title="Delete Document" message="Are you sure you want to delete this document?" confirmLabel="Delete" variant="danger" />
    </div>
  );
};

export default CourseDocuments;
