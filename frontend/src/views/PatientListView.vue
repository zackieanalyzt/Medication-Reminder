<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="ค้นหาชื่อผู้ป่วย..."
        class="px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
      />
      <router-link
        to="/patients/new"
        class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
      >
        + เพิ่มผู้ป่วยใหม่
      </router-link>
    </div>

    <div v-if="loading" class="text-center text-gray-500">กำลังโหลด...</div>

    <div v-else-if="error" class="p-4 bg-red-50 text-red-600 rounded-lg">
      {{ error }}
    </div>

    <div v-else-if="filteredPatients.length === 0" class="text-center text-gray-500">
      ไม่พบผู้ป่วย
    </div>

    <div v-else class="space-y-2">
      <div
        v-for="patient in filteredPatients"
        :key="patient.id"
        class="bg-white p-4 rounded-lg shadow hover:shadow-md transition flex justify-between items-center"
      >
        <div>
          <h3 class="text-lg font-semibold text-gray-800">{{ patient.full_name_th }}</h3>
          <p class="text-sm text-gray-500">อายุ: {{ patient.age || '-' }} ปี | เพศ: {{ patient.gender || '-' }}</p>
        </div>
        <div class="space-x-2">
          <router-link
            :to="`/patients/${patient.id}/medications`"
            class="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition inline-block"
          >
            ยา
          </router-link>
          <router-link
            :to="`/patients/${patient.id}/edit`"
            class="px-4 py-2 bg-yellow-600 text-white rounded hover:bg-yellow-700 transition inline-block"
          >
            แก้ไข
          </router-link>
          <button
            @click="deletePatient(patient.id)"
            class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition"
          >
            ลบ
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { usePatientsStore } from '../stores/patients'
import { patientsApi } from '../api/patients'

const store = usePatientsStore()
const searchQuery = ref('')
const loading = ref(false)
const error = ref<string | null>(null)

const filteredPatients = computed(() =>
  store.patients.filter(p =>
    p.full_name_th.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
)

const deletePatient = async (id: number) => {
  if (!confirm('ยืนยันการลบผู้ป่วย?')) return
  try {
    await patientsApi.delete(id)
    await store.fetchPatients()
  } catch (e: any) {
    error.value = 'ไม่สามารถลบผู้ป่วยได้'
  }
}

onMounted(async () => {
  loading.value = true
  await store.fetchPatients()
  loading.value = false
})
</script>
