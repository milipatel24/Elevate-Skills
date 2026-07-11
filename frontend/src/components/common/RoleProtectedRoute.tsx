import React from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { getUserRole, getDashboardRoute } from '@/utils/token';

interface RoleProtectedRouteProps {
  allowedRoles: string[];
}

const RoleProtectedRoute: React.FC<RoleProtectedRouteProps> = ({ allowedRoles }) => {
  const userRole = getUserRole();

  if (!userRole || !allowedRoles.includes(userRole)) {
    // If the user's role isn't allowed, redirect to their own dashboard
    // If they have no role, getDashboardRoute will return /login
    return <Navigate to={getDashboardRoute(userRole)} replace />;
  }

  return <Outlet />;
};

export default RoleProtectedRoute;
