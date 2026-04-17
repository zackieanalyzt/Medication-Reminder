import api from './client'

export interface DoseTime {
  id?: number
  time_of_day: string // "HH:MM" format
  meal_type?: 'before_meal' | 'after_meal' | 'bedtime' | 'custom'
}

export interface PatientMedication {
  id: number
  patient_id: number
  medication_name_th: string
  strength?: string
  dosage_form?: string
  dose_amount?: string
  quantity_received?: number
  frequency_per_day?: number
  instruction_th?: string
  start_date?: string
  dose_times: DoseTime[]
  created_at: string
  updated_at: string
}

export interface PatientMedicationCreate {
  medication_name_th: string
  strength?: string
  dosage_form?: string
  dose_amount?: string
  quantity_received?: number
  frequency_per_day?: number
  instruction_th?: string
  start_date?: string
  dose_times?: DoseTime[]
}

export const patientMedicationsApi = {
  list: (patientId: number, skip = 0, limit = 50) =>
    api.get(`/patients/${patientId}/medications`, { params: { skip, limit } }),

  get: (medicationId: number) =>
    api.get(`/medications/${medicationId}`),

  create: (patientId: number, data: PatientMedicationCreate) =>
    api.post(`/patients/${patientId}/medications`, data),

  update: (medicationId: number, data: Partial<PatientMedicationCreate>) =>
    api.put(`/medications/${medicationId}`, data),

  delete: (medicationId: number) =>
    api.delete(`/medications/${medicationId}`),
}
