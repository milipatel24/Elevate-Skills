// src/components/common/FileUpload.tsx
import React, { useCallback, useRef, useState } from 'react';
import { UploadCloud, X, FileText } from 'lucide-react';

interface FileUploadProps {
  onChange: (files: File[]) => void;
  accept?: string;
  multiple?: boolean;
  label?: string;
  error?: string;
  value?: File[];
  maxSizeMB?: number;
}

const FileUpload: React.FC<FileUploadProps> = ({
  onChange, accept, multiple = false, label, error, value = [], maxSizeMB = 10,
}) => {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragOver, setDragOver] = useState(false);

  const handleFiles = useCallback(
    (fileList: FileList | null) => {
      if (!fileList) return;
      const files = Array.from(fileList).filter((f) => f.size <= maxSizeMB * 1024 * 1024);
      onChange(multiple ? [...value, ...files] : files.slice(0, 1));
    },
    [onChange, multiple, value, maxSizeMB]
  );

  const removeFile = (index: number) => {
    onChange(value.filter((_, i) => i !== index));
  };

  return (
    <div className="w-full">
      {label && <p className="mb-1.5 text-sm font-medium text-slate-700">{label}</p>}
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => { e.preventDefault(); setDragOver(false); handleFiles(e.dataTransfer.files); }}
        onClick={() => inputRef.current?.click()}
        className={`flex cursor-pointer flex-col items-center gap-2 rounded-lg border-2 border-dashed p-6 transition-colors ${
          dragOver ? 'border-blue-400 bg-blue-50' : 'border-slate-300 hover:border-slate-400'
        }`}
      >
        <UploadCloud className="h-8 w-8 text-slate-400" />
        <p className="text-sm text-slate-500">
          Drag & drop or <span className="font-medium text-blue-600">browse</span>
        </p>
        <p className="text-xs text-slate-400">Max {maxSizeMB}MB{accept ? ` · ${accept}` : ''}</p>
        <input ref={inputRef} type="file" accept={accept} multiple={multiple} className="hidden" onChange={(e) => handleFiles(e.target.files)} />
      </div>
      {value.length > 0 && (
        <ul className="mt-2 space-y-1">
          {value.map((file, i) => (
            <li key={i} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-sm">
              <span className="flex items-center gap-2 truncate text-slate-700">
                <FileText className="h-4 w-4 shrink-0 text-slate-400" />
                {file.name}
              </span>
              <button type="button" onClick={(e) => { e.stopPropagation(); removeFile(i); }} className="text-slate-400 hover:text-red-500">
                <X className="h-4 w-4" />
              </button>
            </li>
          ))}
        </ul>
      )}
      {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
    </div>
  );
};

export default FileUpload;
