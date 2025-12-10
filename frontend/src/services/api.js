import axios from 'axios';

// Create axios instance
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 30000,
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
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

// Authentication API
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (data) => api.put('/auth/profile', data),
};

// Scans API
export const scansAPI = {
  getScans: (params = {}) => api.get('/scans', { params }),
  getScan: (id) => api.get(`/scans/${id}`),
  createScan: (scanData) => api.post('/scans', scanData),
  getScanVulnerabilities: (id) => api.get(`/scans/${id}/vulnerabilities`),
  stopScan: (id) => api.post(`/scans/${id}/stop`),
  downloadReport: (id) => api.get(`/scans/${id}/report/pdf`, { responseType: 'blob' }),
};

// Admin API
export const adminAPI = {
  getUsers: (params = {}) => api.get('/users', { params }),
  getStats: () => api.get('/stats'),
};

// Utility functions
export const downloadFile = (blob, filename) => {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};

export default api;