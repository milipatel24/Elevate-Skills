import React, { useState } from 'react';
import Button from '@/components/ui/Button';

interface ReasonModalProps {
  isOpen: boolean;
  title: string;
  description: string;
  placeholder: string;
  submitLabel: string;
  isDestructive?: boolean;
  isLoading?: boolean;
  error?: string;
  onClose: () => void;
  onSubmit: (text: string) => void;
}

const ReasonModal: React.FC<ReasonModalProps> = ({
  isOpen,
  title,
  description,
  placeholder,
  submitLabel,
  isDestructive = false,
  isLoading = false,
  error,
  onClose,
  onSubmit
}) => {
  const [text, setText] = useState('');

  if (!isOpen) return null;

  const handleSubmit = () => {
    onSubmit(text);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm p-4">
      <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl">
        <h3 className="text-lg font-bold text-slate-900 mb-2">{title}</h3>
        <p className="text-sm text-slate-500 mb-4">{description}</p>
        
        {error && (
          <div className="mb-4 rounded bg-red-50 p-3 text-sm text-red-600 border border-red-100">
            {error}
          </div>
        )}
        
        <textarea
          className="w-full h-32 rounded-lg border border-slate-300 p-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 mb-6"
          placeholder={placeholder}
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        
        <div className="flex gap-3 w-full justify-end">
          <Button 
            variant="outlined" 
            onClick={() => { setText(''); onClose(); }}
            disabled={isLoading}
          >
            Cancel
          </Button>
          <Button 
            className={isDestructive ? '!bg-red-600 hover:!bg-red-700 text-white' : ''}
            onClick={handleSubmit}
            disabled={isLoading}
          >
            {isLoading ? 'Submitting...' : submitLabel}
          </Button>
        </div>
      </div>
    </div>
  );
};

export default ReasonModal;
