import axios from 'axios';

const api = axios.create({ baseURL: '/api/v1' });

export const Projects = {
  list: () => api.get('/projects').then(r => r.data),
  get: (id) => api.get(`/projects/${id}`).then(r => r.data),
  create: (payload) => api.post('/projects', payload).then(r => r.data),
  remove: (id) => api.delete(`/projects/${id}`),
  branches: (id) => api.get(`/projects/${id}/branches`).then(r => r.data),
  pulls: (id, state = 'open') => api.get(`/projects/${id}/pulls`, { params: { state } }).then(r => r.data),
};

const feature = (name) => ({
  analyze: (projectId, payload) =>
    api.post(`/${name}/projects/${projectId}/analyze`, payload).then(r => r.data),
  list: (projectId) =>
    api.get(`/${name}/projects/${projectId}/analyses`).then(r => r.data),
  get: (analysisId) =>
    api.get(`/${name}/analyses/${analysisId}`).then(r => r.data),
  remove: (analysisId) =>
    api.delete(`/${name}/analyses/${analysisId}`),
});

export const PreDevelopment = feature('predevelopment');
export const PreDeployment = feature('predeployment');

export default api;
