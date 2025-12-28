import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Wards API
export const getWards = () => api.get('/wards');
export const getWardDetails = (wardId) => api.get(`/ward/${wardId}`);

// Risk API
export const getRiskScores = () => api.get('/risk');
export const getHighRiskWards = () => api.get('/risk/high');

// Predictions API
export const runPredictions = () => api.post('/predict');
export const getPredictions = () => api.get('/predictions');

// Statistics API
export const getStatistics = () => api.get('/stats');

// Health Check
export const healthCheck = () => api.get('/health');

export default api;
