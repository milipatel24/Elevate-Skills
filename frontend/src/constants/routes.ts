export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  FORGOT_PASSWORD: '/forgot-password',
  RESET_PASSWORD: '/reset-password',

  // Student
  STUDENT_DASHBOARD: '/student',
  STUDENT_EXPLORE: '/student/explore',
  STUDENT_COURSES: '/student/courses',
  STUDENT_COURSE_PLAYER: '/student/courses/:enrollmentId',
  STUDENT_QUIZ: '/student/courses/:enrollmentId/quiz',
  STUDENT_CHAT: '/student/courses/:courseId/chat',
  STUDENT_CERTIFICATES: '/student/certificates',
  STUDENT_CERTIFICATE_DETAIL: '/student/certificates/:certificateId',
  STUDENT_PROFILE: '/student/profile',

  // Public/Protected
  COURSE_DETAIL: '/courses/:courseId',
  INSTRUCTOR_PROFILE: '/instructors/:instructorId',
  CERTIFICATE_VERIFY: '/certificates/verify',

  // Instructor
  INSTRUCTOR_DASHBOARD: '/instructor',
  INSTRUCTOR_COURSES: '/instructor/courses',
  INSTRUCTOR_COURSE_NEW: '/instructor/courses/new',
  INSTRUCTOR_COURSE_EDIT: '/instructor/courses/:id/edit',
  INSTRUCTOR_PROFILE_PAGE: '/instructor/profile',

  // Admin
  ADMIN_DASHBOARD: '/admin',

  NOT_FOUND: '*',
} as const;
