// src/components/instructor/ArticleContentForm.tsx
import React, { useState, useEffect } from 'react';
import Button from '@/components/ui/Button';

interface Props {
  defaultContent?: string;
  onSubmit: (content: string) => void;
  onDelete?: () => void;
  isEdit: boolean;
  loading: boolean;
}

const ArticleContentForm: React.FC<Props> = ({ defaultContent = '', onSubmit, onDelete, isEdit, loading }) => {
  const [content, setContent] = useState(defaultContent);

  useEffect(() => { setContent(defaultContent); }, [defaultContent]);

  return (
    <div className="space-y-4">
      <label className="block text-sm font-medium text-slate-700">Article Content</label>
      <textarea
        value={content}
        onChange={(e) => setContent(e.target.value)}
        rows={10}
        className="w-full rounded-lg border border-slate-300 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        placeholder="Write your article content here…"
      />
      <div className="flex justify-end gap-3 pt-2">
        {isEdit && onDelete && (
          <Button variant="outlined" type="button" className="!text-red-600 !border-red-300 hover:!bg-red-50" onClick={onDelete}>
            Delete Article
          </Button>
        )}
        <Button variant="primary" onClick={() => onSubmit(content)} disabled={loading}>
          {loading ? 'Saving…' : isEdit ? 'Update Article' : 'Add Article'}
        </Button>
      </div>
    </div>
  );
};

export default ArticleContentForm;
