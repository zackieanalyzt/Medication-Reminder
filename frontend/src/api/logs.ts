import api from './client'

export interface MedicationLog {
  id: number
  course_item_id: number
  scheduled_time?: string
  taken_at?: string
  status?: 'taken' | 'skipped' | 'missed'
  note_th?: string
  created_at?: string
  updated_at?: string
}

export interface LogCreate {
  scheduled_time?: string
  taken_at?: string
  status?: 'taken' | 'skipped' | 'missed'
  note_th?: string
}

export const logsApi = {
  listByItem: (itemId: number, skip = 0, limit = 50) =>
    api.get(`/course-items/${itemId}/logs`, { params: { skip, limit } }),
  get: (id: number) =>
    api.get(`/logs/${id}`),
  create: (itemId: number, data: LogCreate) =>
    api.post(`/course-items/${itemId}/logs`, data),
  update: (id: number, data: LogCreate) =>
    api.put(`/logs/${id}`, data),
  delete: (id: number) =>
    api.delete(`/logs/${id}`),
}
