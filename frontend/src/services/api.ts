import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || '/api/v1'

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
})

// Interceptor para añadir token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('idp_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Interceptor para manejar 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('idp_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api

// Auth
export const authApi = {
  login: (username: string, password: string) =>
    api.post('/auth/login', { username, password }),
}

// Dashboard
export const dashboardApi = {
  getStats: () => api.get('/dashboard'),
}

// Documents
export const documentsApi = {
  list: (params?: { status?: string; detected_type?: string; page?: number; page_size?: number }) =>
    api.get('/documents', { params }),
  get: (id: string) => api.get(`/documents/${id}`),
  upload: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/documents', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  reprocess: (id: string) => api.post(`/documents/${id}/reprocess`),
  correct: (id: string, correctedData: Record<string, any>, notes?: string) =>
    api.post(`/documents/${id}/correct`, { corrected_data: correctedData, notes }),
  getLogs: (id: string) => api.get(`/documents/${id}/logs`),
  getFile: (id: string) => `${API_URL}/documents/${id}/file`,
}

// Document Types
export const documentTypesApi = {
  list: (activeOnly?: boolean) => api.get('/document-types', { params: { active_only: activeOnly } }),
  get: (id: string) => api.get(`/document-types/${id}`),
  create: (data: any) => api.post('/document-types', data),
  update: (id: string, data: any) => api.put(`/document-types/${id}`, data),
  delete: (id: string) => api.delete(`/document-types/${id}`),
}

// Field Definitions
export const fieldDefinitionsApi = {
  listByType: (typeId: string) => api.get(`/field-definitions/by-type/${typeId}`),
  get: (id: string) => api.get(`/field-definitions/${id}`),
  create: (data: any) => api.post('/field-definitions', data),
  update: (id: string, data: any) => api.put(`/field-definitions/${id}`, data),
  delete: (id: string) => api.delete(`/field-definitions/${id}`),
}

// Feedback
export const feedbackApi = {
  list: (params?: { page?: number; page_size?: number }) => api.get('/feedback', { params }),
  byDocument: (docId: string) => api.get(`/feedback/by-document/${docId}`),
}

// Export
export const exportApi = {
  json: (id: string) => api.get(`/export/${id}/json`),
  csv: (id: string) => api.get(`/export/${id}/csv`, { responseType: 'text' }),
  text: (id: string) => api.get(`/export/${id}/text`, { responseType: 'text' }),
}
