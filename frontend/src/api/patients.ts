import api from './client'

export interface Patient {
  id: number
  full_name_th: string
  age?: number
  gender?: 'male' | 'female' | 'other'
  created_at?: string
  updated_at?: string
}

export interface PatientCreate {
  full_name_th: string
  age?: number
  gender?: 'male' | 'female' | 'other'
}

export const patientsApi = {
  list: (skip = 0, limit = 50) =>
    api.get('/patients', { params: { skip, limit } }),
  get: (id: number) =>
    api.get(`/patients/${id}`),
  create: (data: PatientCreate) =>
    api.post('/patients', data),
  update: (id: number, data: PatientCreate) =>
    api.put(`/patients/${id}`, data),
  delete: (id: number) =>
    api.delete(`/patients/${id}`),
}
