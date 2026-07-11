import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ROUTES } from '@/constants/routes';

// Public Pages
import Landing from '@/pages/public/Landing';
import Login from '@/pages/public/Login';
import Register from '@/pages/public/Register';
import NotFound from '@/pages/public/NotFound';
import ForgotPassword from '@/pages/public/ForgotPassword';
import ResetPassword from '@/pages/public/ResetPassword';
import CourseDetail from '@/pages/public/CourseDetail';
import InstructorPublicProfile from '@/pages/public/InstructorProfile';
import CertificateVerify from '@/pages/public/CertificateVerify';

// Student Pages
import StudentDashboard from '@/pages/student/StudentDashboard';
import ExploreCourses from '@/pages/student/ExploreCourses';
import MyCourses from '@/pages/student/MyCourses';
import CoursePlayer from '@/pages/student/CoursePlayer';
import CourseQuiz from '@/pages/student/CourseQuiz';
import AITutorChat from '@/pages/student/AITutorChat';
import Certificates from '@/pages/student/Certificates';
import StudentProfile from '@/pages/student/StudentProfile';

// Instructor Pages
import InstructorDashboard from '@/pages/instructor/InstructorDashboard';
import InstructorMyCourses from '@/pages/instructor/MyCourses';
import CourseCreate from '@/pages/instructor/CourseCreate';
import CourseEdit from '@/pages/instructor/CourseEdit';
import InstructorProfile from '@/pages/instructor/InstructorProfile';

// Admin Pages
import AdminDashboard from '@/pages/admin/AdminDashboard';
import AdminUsers from '@/pages/admin/AdminUsers';
import AdminUserDetail from '@/pages/admin/AdminUserDetail';
import AdminCourses from '@/pages/admin/AdminCourses';
import AdminCourseDetail from '@/pages/admin/AdminCourseDetail';
import CategoryManagement from '@/pages/admin/CategoryManagement';
import AdminProfile from '@/pages/admin/AdminProfile';

import ProtectedRoute from '@/components/common/ProtectedRoute';
import RoleProtectedRoute from '@/components/common/RoleProtectedRoute';
import DashboardLayout from '@/layouts/DashboardLayout';
import Footer from '@/components/layout/Footer';
import ScrollToTop from '@/components/common/ScrollToTop';

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <ScrollToTop />
      <div className="flex min-h-screen flex-col">
        <div className="flex-1 flex flex-col">
          <Routes>
            {/* Public Routes */}
        <Route path={ROUTES.HOME} element={<Landing />} />
        <Route path={ROUTES.LOGIN} element={<Login />} />
        <Route path={ROUTES.REGISTER} element={<Register />} />
        <Route path={ROUTES.FORGOT_PASSWORD} element={<ForgotPassword />} />
        <Route path={ROUTES.RESET_PASSWORD} element={<ResetPassword />} />
        <Route path={ROUTES.INSTRUCTOR_PROFILE} element={<InstructorPublicProfile />} />
        <Route path={ROUTES.CERTIFICATE_VERIFY} element={<CertificateVerify />} />
        
        {/* Protected Routes */}
        <Route element={<ProtectedRoute />}>
          <Route path={ROUTES.COURSE_DETAIL} element={<CourseDetail />} />
          <Route element={<DashboardLayout />}>
            {/* Protected Student Routes */}
            <Route element={<RoleProtectedRoute allowedRoles={['student']} />}>
              <Route path={ROUTES.STUDENT_DASHBOARD} element={<StudentDashboard />} />
              <Route path={ROUTES.STUDENT_EXPLORE} element={<ExploreCourses />} />
              <Route path={ROUTES.STUDENT_COURSES} element={<MyCourses />} />
              <Route path={ROUTES.STUDENT_COURSE_PLAYER} element={<CoursePlayer />} />
              <Route path={ROUTES.STUDENT_QUIZ} element={<CourseQuiz />} />
              <Route path={ROUTES.STUDENT_CHAT} element={<AITutorChat />} />
              <Route path={ROUTES.STUDENT_CERTIFICATES} element={<Certificates />} />
              <Route path={ROUTES.STUDENT_PROFILE} element={<StudentProfile />} />
            </Route>
            
            {/* Protected Instructor Routes */}
            <Route element={<RoleProtectedRoute allowedRoles={['instructor']} />}>
              <Route path={ROUTES.INSTRUCTOR_DASHBOARD} element={<InstructorDashboard />} />
              <Route path={ROUTES.INSTRUCTOR_COURSES} element={<InstructorMyCourses />} />
              <Route path={ROUTES.INSTRUCTOR_COURSE_NEW} element={<CourseCreate />} />
              <Route path={ROUTES.INSTRUCTOR_COURSE_EDIT} element={<CourseEdit />} />
              <Route path={ROUTES.INSTRUCTOR_PROFILE_PAGE} element={<InstructorProfile />} />
            </Route>
            
            {/* Protected Admin Routes */}
            <Route element={<RoleProtectedRoute allowedRoles={['admin']} />}>
              <Route path={ROUTES.ADMIN_DASHBOARD} element={<AdminDashboard />} />
              <Route path="/admin/users" element={<AdminUsers />} />
              <Route path="/admin/users/:userId" element={<AdminUserDetail />} />
              <Route path="/admin/courses" element={<AdminCourses />} />
              <Route path="/admin/courses/:courseId" element={<AdminCourseDetail />} />
              <Route path="/admin/categories" element={<CategoryManagement />} />
              <Route path="/admin/profile" element={<AdminProfile />} />
            </Route>
          </Route>
        </Route>

        {/* Catch-all 404 Route */}
        <Route path="*" element={<NotFound />} />
      </Routes>
        </div>
        <Footer />
      </div>
    </BrowserRouter>
  );
};

export default App;
