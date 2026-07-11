import axiosInstance from '@/api/axios';

// Centralized service for lesson content (video/article) API calls

export const lessonContentService = {
  // GET /lessons/:lessonId/video — fetch video data for a lesson 
  getVideo: (lessonId: string) =>
    axiosInstance.get(`/api/v1/lessons/${lessonId}/video`),

  // GET /lessons/:lessonId/article — fetch article data for a lesson 
  getArticle: (lessonId: string) =>
    axiosInstance.get(`/api/v1/lessons/${lessonId}/article`),
};
