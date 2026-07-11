import { setItem, getItem, removeItem } from './localStorage';

const TOKEN_KEY = 'elevate_skills_token';
const REFRESH_TOKEN_KEY = 'elevate_skills_refresh_token';

export const setToken = (token: string): void => {
  setItem(TOKEN_KEY, token);
};

export const getToken = (): string | null => {
  return getItem(TOKEN_KEY);
};

export const removeToken = (): void => {
  removeItem(TOKEN_KEY);
};

export const setRefreshToken = (token: string): void => {
  setItem(REFRESH_TOKEN_KEY, token);
};

export const getRefreshToken = (): string | null => {
  return getItem(REFRESH_TOKEN_KEY);
};

export const removeRefreshToken = (): void => {
  removeItem(REFRESH_TOKEN_KEY);
};

const USER_KEY = 'elevate_skills_user';

export const setUser = (user: any): void => {
  setItem(USER_KEY, JSON.stringify(user));
};

export const getUser = (): any | null => {
  const userStr = getItem(USER_KEY);
  if (!userStr) return null;
  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
};

export const removeUser = (): void => {
  removeItem(USER_KEY);
};

export const getUserRole = (): string | null => {
  return getUser()?.role || null;
};

export const isAuthenticated = (): boolean => {
  return !!getToken() && !!getUser();
};

export const getDashboardRoute = (role: string | null): string => {
  switch (role) {
    case 'student':
      return '/student';
    case 'instructor':
      return '/instructor';
    case 'admin':
      return '/admin';
    default:
      return '/login';
  }
};
