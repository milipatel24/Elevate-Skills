// src/api/instructor.ts
import axiosInstance from '@/api/axios';
import { ENDPOINTS } from '@/api/endpoints';

export interface InstructorStats {
  total_courses: number;
  total_students: number;
  total_quizzes: number;
}

export const fetchInstructorStats = async (): Promise<InstructorStats> => {
  const { data } = await axiosInstance.get('/api/v1/instructor/stats');
  return data;
};

// course types
export interface InstructorCourse {
  course_id: string;
  instructor_id: string;
  title: string;
  description: string | null;
  short_description: string | null;
  thumbnail_url: string | null;
  price: number | null;
  discount_percentage: number | null;
  level: string | null;
  language: string | null;
  course_status: string;
  category_id: string | null;
  sub_category_id: string | null;
  suggested_category: string | null;
  suggested_subcategory: string | null;
  duration_minutes: number | null;
  published_at: string | null;
  created_at: string;
  updated_at: string | null;
  rejection_reason?: string | null;
  admin_feedback?: string | null;
}

export interface CourseListResponse {
  items: InstructorCourse[];
  pagination: { page: number; limit: number; total_records: number; total_pages: number };
}

export interface CourseListParams {
  page?: number;
  limit?: number;
  status_filter?: string;
  search?: string;
}

// category types
export interface CategoryItem {
  category_id: string;
  category_name: string;
  description: string | null;
  status: string;
}

export interface SubCategoryItem {
  sub_category_id: string;
  category_id: string;
  sub_category_name: string;
  description: string | null;
  status: string;
}

export interface CategoryListResponse {
  items: CategoryItem[];
  pagination: { page: number; limit: number; total_records: number; total_pages: number };
}

export interface SubCategoryListResponse {
  items: SubCategoryItem[];
  pagination: { page: number; limit: number; total_records: number; total_pages: number };
}

// courses
export const fetchInstructorCourses = async (params?: CourseListParams): Promise<CourseListResponse> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.COURSES, { params });
  return data;
};

export const fetchCourse = async (id: string): Promise<InstructorCourse> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.COURSE(id));
  return data;
};

export const createCourse = async (formData: FormData): Promise<InstructorCourse> => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.CREATE_COURSE, formData, {
    headers: { 'Content-Type': undefined },
  });
  return data;
};

export const updateCourse = async (id: string, formData: FormData): Promise<InstructorCourse> => {
  const { data } = await axiosInstance.patch(ENDPOINTS.INSTRUCTOR.COURSE(id), formData, {
    headers: { 'Content-Type': undefined },
  });
  return data;
};

export const deleteCourse = async (id: string): Promise<void> => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.COURSE(id));
};

export const submitCourseForReview = async (id: string): Promise<void> => {
  await axiosInstance.patch(ENDPOINTS.INSTRUCTOR.SUBMIT_COURSE(id));
};

// Categories
export const fetchCategories = async (): Promise<CategoryListResponse> => {
  const { data } = await axiosInstance.get(ENDPOINTS.PUBLIC.CATEGORIES, {
    params: { limit: 100, page: 1 },
  });
  return data;
};

export const fetchSubcategories = async (categoryId?: string): Promise<SubCategoryListResponse> => {
  const params: Record<string, any> = { limit: 100, page: 1 };
  if (categoryId) params.category_id = categoryId;
  const { data } = await axiosInstance.get(ENDPOINTS.PUBLIC.SUBCATEGORIES, { params });
  return data;
};

// Sections
export interface Section {
  section_id: string;
  course_id: string;
  title: string;
  description: string | null;
  sort_order: number;
}

export const fetchSections = async (courseId: string): Promise<Section[]> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.SECTIONS(courseId));
  return Array.isArray(data) ? data : data.items || data.data || [];
};

export const createSection = async (courseId: string, body: { title: string; description?: string }) => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.SECTIONS(courseId), body);
  return data;
};

export const updateSection = async (courseId: string, sectionId: string, body: { title: string; description?: string }) => {
  const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.SECTION(courseId, sectionId), body);
  return data;
};

export const deleteSection = async (courseId: string, sectionId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.SECTION(courseId, sectionId));
};

// Lessons
export interface Lesson {
  lesson_id: string;
  section_id: string;
  title: string;
  is_preview: boolean;
  sort_order: number;
  content_type: string | null;
  created_at: string;
  updated_at: string | null;
}

export const fetchLessons = async (courseId: string, sectionId: string): Promise<Lesson[]> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.LESSONS(courseId, sectionId));
  return Array.isArray(data) ? data : data.items || data.data || [];
};

export const createLesson = async (courseId: string, sectionId: string, body: { title: string; is_preview?: boolean }) => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.LESSONS(courseId, sectionId), body);
  return data;
};

export const updateLesson = async (courseId: string, sectionId: string, lessonId: string, body: { title?: string; is_preview?: boolean }) => {
  const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.LESSON(courseId, sectionId, lessonId), body);
  return data;
};

export const deleteLesson = async (courseId: string, sectionId: string, lessonId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.LESSON(courseId, sectionId, lessonId));
};

export const reorderLessons = async (courseId: string, sectionId: string, lessons: { lesson_id: string; sort_order: number }[]) => {
  const { data } = await axiosInstance.patch(ENDPOINTS.INSTRUCTOR.REORDER_LESSONS(courseId, sectionId), { lessons });
  return data;
};

// Lesson content
export interface VideoContent {
  video_id: string;
  lesson_id: string;
  video_url: string;
  video_source: string | null;
  duration_seconds: number | null;
  thumbnail_url: string | null;
  file_size_mb: number | null;
  processing_status: string;
}

export interface ArticleContent {
  article_id: string;
  lesson_id: string;
  content: string;
}

export const fetchLessonVideo = async (lessonId: string): Promise<VideoContent> => {
  try {
    const { data } = await axiosInstance.get(ENDPOINTS.LESSONS.VIDEO(lessonId));
    return data;
  } catch (error: any) {
    if (error.response?.status === 403 || error.response?.status === 401) {
      const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.LESSON_VIDEO(lessonId), {});
      return data;
    }
    throw error;
  }
};
export const createLessonVideo = async (lessonId: string, formData: FormData) => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.LESSON_VIDEO(lessonId), formData, {
    headers: { 'Content-Type': undefined },
  });
  return data;
};
export const updateLessonVideo = async (lessonId: string, body: Partial<VideoContent>) => {
  const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.LESSON_VIDEO(lessonId), body);
  return data;
};
export const deleteLessonVideo = async (lessonId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.LESSON_VIDEO(lessonId));
};

export const fetchLessonArticle = async (lessonId: string): Promise<ArticleContent> => {
  try {
    const { data } = await axiosInstance.get(ENDPOINTS.LESSONS.ARTICLE(lessonId));
    return data;
  } catch (error: any) {
    if (error.response?.status === 403 || error.response?.status === 401) {
      const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.LESSON_ARTICLE(lessonId), {});
      return data;
    }
    throw error;
  }
};
export const createLessonArticle = async (lessonId: string, body: { content: string }) => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.LESSON_ARTICLE(lessonId), body);
  return data;
};
export const updateLessonArticle = async (lessonId: string, body: { content?: string }) => {
  const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.LESSON_ARTICLE(lessonId), body);
  return data;
};
export const deleteLessonArticle = async (lessonId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.LESSON_ARTICLE(lessonId));
};

// Quiz
export interface Quiz {
  quiz_id: string;
  title: string;
  description: string | null;
  total_marks: number;
  passing_marks: number;
  time_limit_minutes: number | null;
  status?: 'draft' | 'published';
  questions: QuizQuestion[];
}

export interface QuizQuestion {
  question_id: string;
  question_text: string;
  correct_answer?: boolean;
  marks: number;
  sort_order: number;
}

export const fetchQuiz = async (courseId: string): Promise<Quiz> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.QUIZ(courseId));
  return data.data || data;
};
export const createQuiz = async (courseId: string, body: Omit<Quiz, 'quiz_id' | 'questions'>) => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.QUIZ(courseId), body);
  return data.data || data;
};
export const updateQuiz = async (courseId: string, body: Partial<Omit<Quiz, 'quiz_id' | 'questions'>>) => {
  const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.QUIZ(courseId), body);
  return data.data || data;
};
export const deleteQuiz = async (courseId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.QUIZ(courseId));
};
export const updateQuizStatus = async (courseId: string, status: 'draft' | 'published') => {
  const { data } = await axiosInstance.patch(ENDPOINTS.INSTRUCTOR.QUIZ_STATUS(courseId), { status });
  return data.data || data;
};

export const fetchQuizQuestions = async (courseId: string): Promise<QuizQuestion[]> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.QUIZ_QUESTIONS(courseId));
  return Array.isArray(data) ? data : data.items || data.data || [];
};
export const createQuizQuestion = async (courseId: string, body: Omit<QuizQuestion, 'question_id'>) => {
  const { data } = await axiosInstance.post(ENDPOINTS.INSTRUCTOR.QUIZ_QUESTIONS(courseId), body);
  return data.data || data;
};
export const updateQuizQuestion = async (courseId: string, questionId: string, body: Partial<QuizQuestion>) => {
  const { data } = await axiosInstance.put(ENDPOINTS.INSTRUCTOR.QUIZ_QUESTION(courseId, questionId), body);
  return data.data || data;
};
export const deleteQuizQuestion = async (courseId: string, questionId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.QUIZ_QUESTION(courseId, questionId));
};

// Documents 
export interface CourseDocument {
  document_id: string;
  course_id: string;
  uploaded_by: string;
  file_name: string;
  file_url: string;
  file_size_kb: number | null;
  processing_status: 'pending' | 'processing' | 'ready' | 'failed';
  processed_at: string | null;
  created_at: string;
}

export const fetchDocuments = async (courseId: string): Promise<{ items: CourseDocument[] }> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.DOCUMENTS(courseId));
  return data;
};

export const uploadDocuments = async (courseId: string, files: File[]): Promise<void> => {
  const formData = new FormData();
  files.forEach((f) => formData.append('documents', f));
  await axiosInstance.post(ENDPOINTS.INSTRUCTOR.DOCUMENTS(courseId), formData, {
    headers: { 'Content-Type': undefined },
  });
};

export const deleteDocument = async (courseId: string, documentId: string) => {
  await axiosInstance.delete(ENDPOINTS.INSTRUCTOR.DOCUMENT(courseId, documentId));
};

// Profile
export interface InstructorProfile {
  instructor_profile_id: string;
  user_id: string;
  qualification: string | null;
  expertise: string | null;
  experience_years: number | null;
  bio: string | null;
  linkedin_url: string | null;
}

export const fetchInstructorProfile = async (): Promise<InstructorProfile> => {
  const { data } = await axiosInstance.get(ENDPOINTS.INSTRUCTOR.PROFILE);
  return data;
};

export const updateInstructorProfile = async (body: Partial<InstructorProfile>): Promise<InstructorProfile> => {
  const { data } = await axiosInstance.patch(ENDPOINTS.INSTRUCTOR.PROFILE, body);
  return data;
};
