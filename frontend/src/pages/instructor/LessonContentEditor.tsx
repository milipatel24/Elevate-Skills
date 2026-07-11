// src/pages/instructor/LessonContentEditor.tsx
import React, { useState, useEffect } from 'react';
import { useLessonVideo, useLessonArticle, useCreateVideo, useUpdateVideo, useDeleteVideo, useCreateArticle, useUpdateArticle, useDeleteArticle } from '@/hooks/instructor/useLessonContent';
import VideoContentForm from '@/components/instructor/VideoContentForm';
import ArticleContentForm from '@/components/instructor/ArticleContentForm';
import Spinner from '@/components/common/Spinner';
import Card from '@/components/common/Card';
import ConfirmDialog from '@/components/common/ConfirmDialog';
import Button from '@/components/ui/Button';
import { useToast } from '@/components/common/Toast';
import { ArrowLeft, Video, FileText } from 'lucide-react';
import type { Lesson } from '@/api/instructor';

interface Props {
  lesson: Lesson;
  initialType?: 'video' | 'article';
}

const LessonContentEditor: React.FC<Props> = ({ lesson, initialType }) => {
  const { showToast } = useToast();
  const lessonId = lesson.lesson_id;

  const { data: video, isLoading: vLoading, isError: vError } = useLessonVideo(lessonId);
  const { data: article, isLoading: aLoading, isError: aError } = useLessonArticle(lessonId);

  const hasVideo = lesson.content_type === 'video' || (!vError && !!video);
  const hasArticle = lesson.content_type === 'article' || (!aError && !!article);

  const [contentType, setContentType] = useState<'video' | 'article'>(initialType || 'video');

  useEffect(() => {
    if (initialType) {
      setContentType(initialType);
    } else if (hasArticle && !hasVideo) {
      setContentType('article');
    } else {
      setContentType('video');
    }
  }, [hasVideo, hasArticle, initialType]);

  const createVideo = useCreateVideo(lessonId);
  const updateVideo = useUpdateVideo(lessonId);
  const deleteVideo = useDeleteVideo(lessonId);
  const createArticle = useCreateArticle(lessonId);
  const updateArticle = useUpdateArticle(lessonId);
  const deleteArticle = useDeleteArticle(lessonId);

  const handleSwitchType = (to: 'video' | 'article') => {
    setContentType(to);
  };

  const handleVideoSubmit = (values: any) => {
    const submitVideo = () => {
      if (hasVideo) {
        const body = {
          video_url: values.video_url,
          video_source: values.video_source || undefined,
          duration_seconds: values.duration_seconds ? Number(values.duration_seconds) : undefined,
          thumbnail_url: values.thumbnail_url || undefined,
          file_size_mb: values.file_size_mb ? Number(values.file_size_mb) : undefined,
        };
        updateVideo.mutate(body, { onSuccess: () => showToast('Video updated'), onError: () => showToast('Failed to update video', 'error') });
      } else {
        const formData = new FormData();
        if (values.video_file && values.video_file.length > 0) {
          formData.append('video_file', values.video_file[0]);
        }
        if (values.thumbnail_file && values.thumbnail_file.length > 0) {
          formData.append('thumbnail_file', values.thumbnail_file[0]);
        }
        if (values.video_source) formData.append('video_source', values.video_source);
        if (values.duration_seconds) formData.append('duration_seconds', values.duration_seconds);
        
        createVideo.mutate(formData, { onSuccess: () => showToast('Video uploaded'), onError: () => showToast('Failed to upload video', 'error') });
      }
    };

    if (hasArticle) {
      deleteArticle.mutate(undefined, {
        onSuccess: () => submitVideo(),
      });
    } else {
      submitVideo();
    }
  };

  const handleArticleSubmit = (content: string) => {
    const submitArticle = () => {
      const mutation = hasArticle ? updateArticle : createArticle;
      mutation.mutate({ content }, { onSuccess: () => showToast('Article saved'), onError: () => showToast('Failed to save article', 'error') });
    };

    if (hasVideo) {
      deleteVideo.mutate(undefined, {
        onSuccess: () => submitArticle(),
      });
    } else {
      submitArticle();
    }
  };

  if (vLoading || aLoading) return <Spinner size="lg" label="Loading content…" className="py-16" />;

  return (
    <div className="space-y-6">
      {/* Toggle */}
      <div className="flex gap-2">
        <button onClick={() => handleSwitchType('video')} className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors ${contentType === 'video' ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}>
          <Video className="h-4 w-4" /> Video
        </button>
        <button onClick={() => handleSwitchType('article')} className={`flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors ${contentType === 'article' ? 'bg-blue-600 text-white' : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}>
          <FileText className="h-4 w-4" /> Article
        </button>
      </div>

      <Card>
        {contentType === 'video' ? (
          <VideoContentForm
            isEdit={hasVideo}
            defaultValues={hasVideo && video ? { video_url: video.video_url, video_source: video.video_source || '', duration_seconds: video.duration_seconds?.toString() || '', thumbnail_url: video.thumbnail_url || '', file_size_mb: video.file_size_mb?.toString() || '' } : undefined}
            onSubmit={handleVideoSubmit}
            onDelete={hasVideo ? () => deleteVideo.mutate(undefined, { onSuccess: () => showToast('Video deleted') }) : undefined}
            loading={createVideo.isPending || updateVideo.isPending || deleteArticle.isPending}
          />
        ) : (
          <ArticleContentForm
            isEdit={hasArticle}
            defaultContent={hasArticle && article ? article.content : ''}
            onSubmit={handleArticleSubmit}
            onDelete={hasArticle ? () => deleteArticle.mutate(undefined, { onSuccess: () => showToast('Article deleted') }) : undefined}
            loading={createArticle.isPending || updateArticle.isPending || deleteVideo.isPending}
          />
        )}
      </Card>
    </div>
  );
};

export default LessonContentEditor;
