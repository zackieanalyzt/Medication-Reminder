import api from './client'

export interface Medication {
  id: number
  name_th: string
  dosage_form?: string
  unit?: string
  strength?: string
  route?: string
  image_url?: string
  note_th?: string
}

export interface MedicationCreate {
  name_th: string
  dosage_form?: string
  unit?: string
  strength?: string
  route?: string
  image_url?: string
  note_th?: string
}

export const medicationsApi = {
  list: (skip = 0, limit = 50) =>
    api.get('/medications', { params: { skip, limit } }),
  get: (id: number) =>
    api.get(`/medications/${id}`),
  create: (data: MedicationCreate) =>
    api.post('/medications', data),
  update: (id: number, data: MedicationCreate) =>
    api.put(`/medications/${id}`, data),
  delete: (id: number) =>
    api.delete(`/medications/${id}`),
}
