import { defineStore } from 'pinia'
import { ref } from 'vue'
import { patientsApi, type Patient } from '../api/patients'

export const usePatientsStore = defineStore('patients', () => {
  const patients = ref<Patient[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  const fetchPatients = async () => {
    loading.value = true
    error.value = null
    try {
      const response = await patientsApi.list()
      patients.value = response.data.data
    } catch (e: any) {
      error.value = e.response?.data?.error?.message || 'Failed to fetch patients'
    } finally {
      loading.value = false
    }
  }

  return {
    patients,
    loading,
    error,
    fetchPatients,
  }
})
