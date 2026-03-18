import axios from 'axios';
import { firebaseAuth } from '@/lib/firebase';

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  timeout: 60000, // 60s — nba_api fetches can be slow
});

// Request interceptor — attach a fresh Firebase ID token on every request.
// Firebase automatically refreshes the underlying token when it nears expiry.
// Guard against SSR (firebaseAuth is null on the server).
api.interceptors.request.use(async (config) => {
  const user = firebaseAuth?.currentUser;
  if (user) {
    const token = await user.getIdToken();
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor — redirect to login on 401 (token was revoked server-side)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      window.location.href = '/login';
    }
    return Promise.reject(error);
  },
);
