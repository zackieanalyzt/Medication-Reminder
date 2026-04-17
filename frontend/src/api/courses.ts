import api from './client'

export interface DoseSchedule {
  id?: number
  time_of_day: string
  meal_type?: 'before_meal' | 'after_meal' | 'bedtime' | 'custom'
}

export interface CourseItem {
  id?: number
  medication_id: number
  dosing_type: 'fixed_per_day' | 'interval_hours' | 'fixed_time' | 'prn'
  dose_amount?: string
  interval_hours?: number
  prn_condition_th?: string
  quantity_dispensed?: string
  administration_method_th: string
  instruction_th?: string
  dose_schedules?: DoseSchedule[]
}

export interface MedicationCourse {
  id: number
  patient_id: number
  course_name_th?: string
  start_date: string
  end_date?: string
  stop_condition_th?: string
  is_active: boolean
  course_items?: CourseItem[]
}

export interface CourseCreate {
  course_name_th?: string
  start_date: string
  end_date?: string
  stop_condition_th?: string
  is_active?: boolean
  course_items?: CourseItem[]
}

export const coursesApi = {
  listByPatient: (patientId: number, skip = 0, limit = 50) =>
    api.get(`/patients/${patientId}/courses`, { params: { skip, limit } }),
  get: (id: number) =>
    api.get(`/courses/${id}`),
  create: (patientId: number, data: CourseCreate) =>
    api.post(`/patients/${patientId}/courses`, data),
  update: (id: number, data: CourseCreate) =>
    api.put(`/courses/${id}`, data),
  delete: (id: number) =>
    api.delete(`/courses/${id}`),
  addItem: (courseId: number, item: CourseItem) =>
    api.post(`/courses/${courseId}/items`, item),
  updateItem: (itemId: number, item: CourseItem) =>
    api.put(`/course-items/${itemId}`, item),
  deleteItem: (itemId: number) =>
    api.delete(`/course-items/${itemId}`),
}
