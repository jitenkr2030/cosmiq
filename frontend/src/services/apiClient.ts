import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: any;
}

export const authService = {
  async login(email: string, password: string): Promise<LoginResponse> {
    const response = await api.post('/api/v1/users/login', { email, password });
    return response.data;
  },

  async register(userData: any) {
    const response = await api.post('/api/v1/users/register', userData);
    return response.data;
  },

  async getCurrentUser() {
    const response = await api.get('/api/v1/users/me');
    return response.data;
  },
};

export const chartService = {
  async createChart(chartData: any) {
    const response = await api.post('/api/v1/charts/', chartData);
    return response.data;
  },

  async getUserCharts() {
    const response = await api.get('/api/v1/charts/');
    return response.data;
  },

  async getChart(id: number) {
    const response = await api.get(`/api/v1/charts/${id}`);
    return response.data;
  },
};

export const predictionService = {
  async createPrediction(predictionData: any) {
    const response = await api.post('/api/v1/predictions/', predictionData);
    return response.data;
  },

  async getUserPredictions() {
    const response = await api.get('/api/v1/predictions/');
    return response.data;
  },
};

export const journalService = {
  async createEntry(entryData: any) {
    const response = await api.post('/api/v1/journal/', entryData);
    return response.data;
  },

  async getEntries() {
    const response = await api.get('/api/v1/journal/');
    return response.data;
  },
};

export const chatService = {
  async createSession(sessionData: any) {
    const response = await api.post('/api/v1/chat/sessions', sessionData);
    return response.data;
  },

  async getSessions() {
    const response = await api.get('/api/v1/chat/sessions');
    return response.data;
  },

  async sendMessage(sessionId: number, message: string) {
    const response = await api.post(`/api/v1/chat/sessions/${sessionId}/messages`, {
      content: message,
    });
    return response.data;
  },

  async getMessages(sessionId: number) {
    const response = await api.get(`/api/v1/chat/sessions/${sessionId}/messages`);
    return response.data;
  },
};

export default api;