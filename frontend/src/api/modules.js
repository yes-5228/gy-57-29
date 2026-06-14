import { api } from './client'

export const dashboardApi = {
  summary: () => api.get('/dashboard/summary'),
  lessonStats: () => api.get('/dashboard/lesson-stats'),
}

export const studentApi = {
  list: () => api.get('/students'),
  create: (payload) => api.post('/students', payload),
}

export const coachApi = {
  list: () => api.get('/coaches'),
  create: (payload) => api.post('/coaches', payload),
  setActive: (id, active) => api.patch(`/coaches/${id}/active?active=${active}`, {}),
  listVacations: (coachId) =>
    api.get(`/coaches/vacations${coachId ? `?coach_id=${coachId}` : ''}`),
  createVacation: (payload) => api.post('/coaches/vacations', payload),
  cancelVacation: (id, reason) => api.post(`/coaches/vacations/${id}/cancel`, { reason }),
}

export const appointmentApi = {
  list: () => api.get('/appointments'),
  create: (payload) => api.post('/appointments', payload),
  cancel: (id, reason) => api.post(`/appointments/${id}/cancel`, { reason }),
}
