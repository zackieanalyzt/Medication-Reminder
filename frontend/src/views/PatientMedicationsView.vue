<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center mb-6">
      <div>
        <router-link to="/patients" class="text-blue-600 hover:text-blue-800">← กลับไปยังผู้ป่วย</router-link>
        <h2 class="text-2xl font-bold text-gray-800 mt-2">ยาของ {{ patientName }}</h2>
      </div>
      <router-link
        :to="`/patients/${patientId}/medications/new`"
        class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
      >
        + เพิ่มยาใหม่
      </router-link>
    </div>

    <div v-if="loading" class="text-center text-gray-500">กำลังโหลด...</div>

    <div v-else-if="error" class="p-4 bg-red-50 text-red-600 rounded-lg">
      {{ error }}
    </div>

    <div v-else-if="medications.length === 0" class="text-center text-gray-500 py-8">
      ไม่มียา
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="med in medications"
        :key="med.id"
        class="bg-white p-4 rounded-lg shadow hover:shadow-md transition"
      >
        <div class="flex justify-between items-start mb-3">
          <div>
            <h3 class="text-lg font-semibold text-gray-800">{{ med.medication_name_th }}</h3>
            <p v-if="med.strength" class="text-sm text-gray-600">{{ med.strength }}</p>
            <p v-if="med.dosage_form" class="text-sm text-gray-600">{{ med.dosage_form }}</p>
          </div>
          <div class="space-x-2">
            <router-link
              :to="`/patients/${patientId}/medications/${med.id}/edit`"
              class="px-3 py-1 bg-yellow-600 text-white rounded hover:bg-yellow-700 transition text-sm"
            >
              แก้ไข
            </router-link>
            <button
              @click="deleteMedication(med.id)"
              class="px-3 py-1 bg-red-600 text-white rounded hover:bg-red-700 transition text-sm"
            >
              ลบ
            </button>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-2 text-sm text-gray-600 mb-3">
          <div v-if="med.dose_amount">ปริมาณต่อครั้ง: {{ med.dose_amount }}</div>
          <div v-if="med.quantity_received">จำนวนที่ได้รับ: {{ med.quantity_received }}</div>
          <div v-if="med.frequency_per_day">ความถี่: {{ med.frequency_per_day }} ครั้ง/วัน</div>
          <div v-if="med.start_date">วันเริ่มต้น: {{ med.start_date }}</div>
        </div>

        <div v-if="med.instruction_th" class="text-sm text-gray-600 mb-3 italic">
          หมายเหตุ: {{ med.instruction_th }}
        </div>

        <div v-if="med.dose_times && med.dose_times.length > 0" class="bg-gray-50 p-3 rounded">
          <p class="text-sm font-semibold text-gray-700 mb-2">เวลาการรับประทาน:</p>
          <div class="space-y-1">
            <div v-for="dose in med.dose_times" :key="dose.id" class="text-sm text-gray-600 flex items-center">
              <span class="font-mono">{{ dose.time_of_day }}</span>
              <span v-if="dose.meal_type" class="ml-2 text-gray-500">({{ getMealTypeLabel(dose.meal_type) }})</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { patientMedicationsApi, PatientMedication } from '../api/patientMedications'
import { patientsApi } from '../api/patients'

const route = useRoute()
const patientId = Number(route.params.patientId)
const medications = ref<PatientMedication[]>([])
const patientName = ref('')
const loading = ref(false)
const error = ref<string | null>(null)

const getMealTypeLabel = (type: string) => {
  const labels: Record<string, string> = {
    before_meal: 'ก่อนอาหาร',
    after_meal: 'หลังอาหาร',
    bedtime: 'ก่อนนอน',
    custom: 'อื่นๆ',
  }
  return labels[type] || type
}

const deleteMedication = async (id: number) => {
  if (!confirm('ยืนยันการลบยา?')) return
  try {
    await patientMedicationsApi.delete(id)
    await loadMedications()
  } catch (e: any) {
    error.value = 'ไม่สามารถลบยาได้'
  }
}

const loadMedications = async () => {
  try {
    const response = await patientMedicationsApi.list(patientId)
    medications.value = response.data.data
  } catch (e: any) {
    error.value = 'ไม่สามารถโหลดยาได้'
  }
}

onMounted(async () => {
  loading.value = true
  try {
    const patientResponse = await patientsApi.get(patientId)
    patientName.value = patientResponse.data.full_name_th
    await loadMedications()
  } catch (e: any) {
    error.value = 'ไม่สามารถโหลดข้อมูลได้'
  } finally {
    loading.value = false
  }
})
</script>
