import axios from 'axios';
import { extractErrorMessage } from '../utils/error';
import {
  AuthResponse,
  User,
  Interview,
  PerformanceReport,
  QuestionBankItem,
  DashboardAnalytics
} from '../types';

// Default to same-origin relative path so Vercel rewrites (/api/*) and Vite dev proxy work seamlessly
const API_BASE_URL = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to attach JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor to handle 401s and normalize error messages gracefully
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      const isAuthRoute =
        error.config?.url?.includes('/api/auth/login') ||
        error.config?.url?.includes('/api/auth/register');
      if (!isAuthRoute) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        if (window.location.pathname !== '/login') {
          window.location.href = '/login';
        }
      }
    }

    const parsedMessage = extractErrorMessage(error, error?.message || 'Request failed.');
    if (error && typeof error === 'object') {
      error.userMessage = parsedMessage;
      error.message = parsedMessage;
    }

    return Promise.reject(error);
  }
);

export const authApi = {
  login: async (credentials: { email: string; password: string }): Promise<AuthResponse> => {
    const res = await api.post<AuthResponse>('/api/auth/login', credentials);
    return res.data;
  },
  register: async (data: {
    email: string;
    password: string;
    full_name: string;
    target_role?: string;
    experience_level?: string;
  }): Promise<AuthResponse> => {
    const res = await api.post<AuthResponse>('/api/auth/register', data);
    return res.data;
  },
  getMe: async (): Promise<User> => {
    const res = await api.get<User>('/api/auth/me');
    return res.data;
  },
  forgotPassword: async (email: string) => {
    const res = await api.post('/api/auth/forgot-password', { email });
    return res.data;
  },
  resetPassword: async (token: string, new_password: string) => {
    const res = await api.post('/api/auth/reset-password', { token, new_password });
    return res.data;
  },
};

export const userApi = {
  getProfile: async (): Promise<User> => {
    const res = await api.get<User>('/api/users/profile');
    return res.data;
  },
  updateProfile: async (data: Partial<User>): Promise<User> => {
    const res = await api.put<User>('/api/users/profile', data);
    return res.data;
  },
};

export const interviewApi = {
  create: async (data: {
    job_role: string;
    interview_type: string;
    difficulty: string;
    mode: string;
    total_questions: number;
  }): Promise<Interview> => {
    const res = await api.post<Interview>('/api/interviews', data);
    return res.data;
  },
  list: async (filters?: { role?: string; status?: string }): Promise<Interview[]> => {
    const res = await api.get<Interview[]>('/api/interviews', { params: filters });
    return res.data;
  },
  getDetail: async (id: string): Promise<Interview> => {
    const res = await api.get<Interview>(`/api/interviews/${id}`);
    return res.data;
  },
  getReport: async (id: string): Promise<PerformanceReport> => {
    const res = await api.get<PerformanceReport>(`/api/interviews/${id}/report`);
    return res.data;
  },
  submitAnswer: async (
    interviewId: string,
    questionId: string,
    data: { answer_text: string; audio_duration_seconds?: number }
  ) => {
    const res = await api.post(`/api/interviews/${interviewId}/questions/${questionId}/answer`, data);
    return res.data;
  },
};

export const questionBankApi = {
  list: async (params?: {
    category?: string;
    difficulty?: string;
    search?: string;
    favorites_only?: boolean;
  }): Promise<QuestionBankItem[]> => {
    const res = await api.get<QuestionBankItem[]>('/api/question-bank', { params });
    return res.data;
  },
  getCategories: async (): Promise<string[]> => {
    const res = await api.get<string[]>('/api/question-bank/categories');
    return res.data;
  },
  toggleFavorite: async (id: string) => {
    const res = await api.post(`/api/question-bank/${id}/favorite`);
    return res.data;
  },
  generate: async (payload: { category: string; difficulty?: string }): Promise<QuestionBankItem[]> => {
    const res = await api.post<QuestionBankItem[]>('/api/question-bank/generate', payload);
    return res.data;
  },
};

export const analyticsApi = {
  getDashboard: async (): Promise<DashboardAnalytics> => {
    const res = await api.get<DashboardAnalytics>('/api/analytics/dashboard');
    return res.data;
  },
};

export default api;
