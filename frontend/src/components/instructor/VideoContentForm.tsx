// src/components/instructor/VideoContentForm.tsx
import React from 'react';
import { useForm } from 'react-hook-form';
import Input from '@/components/common/Input';
import Button from '@/components/ui/Button';

interface VideoFormValues {
  video_url: string;
  video_source: string;
  duration_seconds: string;
  thumbnail_url: string;
  file_size_mb: string;
  video_file: FileList;
  thumbnail_file: FileList;
}

interface Props {
  defaultValues?: Partial<VideoFormValues>;
  onSubmit: (values: VideoFormValues) => void;
  onDelete?: () => void;
  isEdit: boolean;
  loading: boolean;
}

const VideoContentForm: React.FC<Props> = ({ defaultValues, onSubmit, onDelete, isEdit, loading }) => {
  const { register, handleSubmit, formState: { errors } } = useForm<VideoFormValues>({ defaultValues });

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      {!isEdit ? (
        <Input label="Video File *" type="file" accept="video/*" {...register('video_file', { required: 'Video file is required' })} error={errors.video_file?.message} />
      ) : (
        <Input label="Video URL *" {...register('video_url', { required: 'Video URL is required' })} error={errors.video_url?.message} placeholder="https://..." />
      )}
      
      <div className="grid gap-4 sm:grid-cols-2">
        <Input label="Video Source" {...register('video_source')} placeholder="e.g. youtube, vimeo" />
        <Input label="Duration (seconds)" type="number" {...register('duration_seconds')} />
        
        {!isEdit ? (
          <Input label="Thumbnail File" type="file" accept="image/*" {...register('thumbnail_file')} />
        ) : (
          <Input label="Thumbnail URL" {...register('thumbnail_url')} />
        )}

        {isEdit && <Input label="File Size (MB)" type="number" {...register('file_size_mb')} />}
      </div>
      <div className="flex justify-end gap-3 pt-2">
        {isEdit && onDelete && (
          <Button variant="outlined" type="button" className="!text-red-600 !border-red-300 hover:!bg-red-50" onClick={onDelete}>
            Delete Video
          </Button>
        )}
        <Button variant="primary" type="submit" disabled={loading}>
          {loading ? 'Saving…' : isEdit ? 'Update Video' : 'Add Video'}
        </Button>
      </div>
    </form>
  );
};

export default VideoContentForm;
