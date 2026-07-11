import axios from 'axios';
import { getToken, setToken, removeToken, getRefreshToken, setRefreshToken, removeRefreshToken, removeUser } from '@/utils/token';
import { ROUTES } from '@/constants/routes';

const axiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
axiosInstance.interceptors.request.use(
  (config) => {
    const token = getToken();
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    if (config.data instanceof FormData && config.headers) {
      delete config.headers['Content-Type'];
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

let isRefreshing = false;
let failedQueue: Array<{ resolve: (value?: unknown) => void; reject: (reason?: any) => void }> = [];

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

// Response interceptor
axiosInstance.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If error is 401 and it's not an auth endpoint that shouldn't be retried
    if (
      error.response &&
      error.response.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      !originalRequest.url?.includes('/auth/login') &&
      !originalRequest.url?.includes('/auth/refresh-token') &&
      !originalRequest.url?.includes('/auth/signup')
    ) {
      const refreshToken = getRefreshToken();

      // If no refresh token exists, immediately log out
      if (!refreshToken) {
        removeToken();
        removeRefreshToken();
        removeUser();
        window.location.href = ROUTES.LOGIN;
        return Promise.reject(error);
      }

      // If already refreshing, queue the request and wait for the new token
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        })
          .then((token) => {
            originalRequest.headers.Authorization = `Bearer ${token}`;
            return axiosInstance(originalRequest);
          })
          .catch((err) => {
            return Promise.reject(err);
          });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        // Use base axios to prevent interceptor loops
        const { data } = await axios.post(`${axiosInstance.defaults.baseURL}/api/v1/auth/refresh-token`, {
          refresh_token: refreshToken,
        });

        // The API returns new access_token and refresh_token
        const newAccessToken = data.access_token || data.token;
        const newRefreshToken = data.refresh_token;

        // Overwrite both tokens in local storage
        setToken(newAccessToken);
        setRefreshToken(newRefreshToken);

        // Update headers for the retry
        axiosInstance.defaults.headers.common['Authorization'] = `Bearer ${newAccessToken}`;
        originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;

        // Resolve queued requests
        processQueue(null, newAccessToken);

        // Retry the original failed request
        return axiosInstance(originalRequest);
      } catch (refreshError) {
        // Refresh token failed/revoked -> clear state and redirect
        processQueue(refreshError, null);
        removeToken();
        removeRefreshToken();
        removeUser();
        window.location.href = ROUTES.LOGIN;
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

export default axiosInstance;
