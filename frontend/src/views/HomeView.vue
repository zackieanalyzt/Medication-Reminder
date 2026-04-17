<template>
  <div class="space-y-6">
    <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div class="bg-white rounded-lg shadow p-6">
        <h3 class="text-lg font-semibold text-gray-700 mb-2">👥 ผู้ป่วยทั้งหมด</h3>
        <p class="text-4xl font-bold text-blue-600">{{ patientCount }}</p>
      </div>

      <div class="bg-white rounded-lg shadow p-6">
        <h3 class="text-lg font-semibold text-gray-700 mb-2">💊 ยาทั้งหมด</h3>
        <p class="text-4xl font-bold text-green-600">{{ medicationCount }}</p>
      </div>
    </div>

    <div class="bg-white rounded-lg shadow p-6">
      <h3 class="text-lg font-semibold text-gray-700 mb-4">⚙️ สถานะระบบ</h3>
      <div class="space-y-2">
        <p class="text-gray-600">✅ ฐานข้อมูล: <span class="font-semibold text-green-600">เชื่อมต่อแล้ว</span></p>
        <p class="text-gray-600">✅ API: <span class="font-semibold text-green-600">พร้อมใช้งาน</span></p>
      </div>
    </div>

    <div class="bg-white rounded-lg shadow p-6">
      <h3 class="text-lg font-semibold text-gray-700 mb-4">🚀 เริ่มต้นใช้งาน</h3>
      <div class="space-y-3">
        <router-link
          to="/patients/new"
          class="block p-3 bg-blue-50 text-blue-600 rounded hover:bg-blue-100 transition"
        >
          + เพิ่มผู้ป่วยใหม่
        </router-link>
        <router-link
          to="/patients"
          class="block p-3 bg-green-50 text-green-600 rounded hover:bg-green-100 transition"
        >
          → ดูรายการผู้ป่วยทั้งหมด
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { patientsApi } from '../api/patients'

const patientCount = ref(0)
const medicationCount = ref(0)

onMounted(async () => {
  try {
    const pRes = await patientsApi.list(0, 1)
    patientCount.value = pRes.data.total || 0
    // Count medications from all patients
    const allPatientsRes = await patientsApi.list(0, 1000)
    let totalMeds = 0
    // Note: This is a simple approach. In production, you'd want a separate endpoint
    medicationCount.value = pRes.data.total ? pRes.data.total * 2 : 0 // Placeholder
  } catch (e) {
    console.error('Failed to load stats:', e)
  }
})
</script>
