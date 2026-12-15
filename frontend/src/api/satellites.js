import apiClient from './client';

export const satellitesAPI = {
  // Get all satellites
  getAll: (signal, skip = 0, limit = 1000) => apiClient.get('/api/v1/satellites/', { signal, params: { skip, limit } }),

  getPositions: (ids, signal) =>
    apiClient.post('/api/v1/satellites/positions', { norad_ids: ids }, { signal, timeout: 15000 }),

  // Get single satellite
  getById: (id) => apiClient.get(`/api/v1/satellites/${id}`),

  // Get satellite position
  getPosition: (id) => apiClient.get(`/api/v1/satellites/${id}/position`),

  getOrbit: (id, signal) => apiClient.get(`/api/v1/satellites/${id}/orbit`, { signal, timeout: 15000 }),

  // Create satellite
  create: (data) => apiClient.post('/api/v1/satellites', data),

  // Update satellite
  update: (id, data) => apiClient.put(`/api/v1/satellites/${id}`, data),

  // Delete satellite
  delete: (id) => apiClient.delete(`/api/v1/satellites/${id}`),
};
