<template>
  <div class="max-w-3xl mx-auto">
    <div class="bg-white rounded-lg shadow p-8">
      <h2 class="text-2xl font-bold text-gray-800 mb-6">
        {{ isEditMode ? 'แก้ไขยา' : 'เพิ่มยาใหม่' }}
      </h2>

      <form @submit.prevent="submitForm" class="space-y-8">
        <!-- Basic Info -->
        <div>
          <h3 class="text-lg font-semibold text-gray-700 mb-4">ข้อมูลพื้นฐาน</h3>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">
                ชื่อยา (ภาษาไทย) *
              </label>
              <input
                v-model="form.medication_name_th"
                type="text"
                required
                class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">ความแรง</label>
                <input
                  v-model="form.strength"
                  type="text"
                  placeholder="mg, mcg..."
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">รูปแบบยา</label>
                <input
                  v-model="form.dosage_form"
                  type="text"
                  placeholder="เม็ด, แคปซูล, ยาน้ำ..."
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">ปริมาณต่อครั้ง</label>
                <input
                  v-model="form.dose_amount"
                  type="text"
                  placeholder="เช่น 1 เม็ด, 5 มล..."
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">ความถี่ (ครั้ง/วัน)</label>
                <input
                  v-model.number="form.frequency_per_day"
                  type="number"
                  min="1"
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">จำนวนที่ได้รับ</label>
                <input
                  v-model.number="form.quantity_received"
                  type="number"
                  step="0.01"
                  placeholder="จำนวนเม็ด/หรือหน่วยอื่น"
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-2">วันที่เริ่มต้น</label>
                <input
                  v-model="form.start_date"
                  type="date"
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">หมายเหตุ/คำแนะนำ</label>
              <textarea
                v-model="form.instruction_th"
                rows="2"
                placeholder="เช่น รับประทานกับน้ำ, ห้ามรับประทานกับ..."
                class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              ></textarea>
            </div>
          </div>
        </div>

        <!-- Dose Times -->
        <div>
          <h3 class="text-lg font-semibold text-gray-700 mb-4">เวลาการรับประทาน</h3>
          <div class="space-y-3">
            <div
              v-for="(dose, index) in form.dose_times"
              :key="index"
              class="flex gap-3 items-end"
            >
              <div class="flex-1">
                <label class="block text-sm font-medium text-gray-700 mb-1">เวลา *</label>
                <input
                  v-model="dose.time_of_day"
                  type="time"
                  required
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div class="flex-1">
                <label class="block text-sm font-medium text-gray-700 mb-1">ความสัมพันธ์กับอาหาร</label>
                <select
                  v-model="dose.meal_type"
                  class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">- เลือก -</option>
                  <option value="before_meal">ก่อนอาหาร</option>
                  <option value="after_meal">หลังอาหาร</option>
                  <option value="bedtime">ก่อนนอน</option>
                  <option value="custom">อื่นๆ</option>
                </select>
              </div>
              <button
                type="button"
                @click="removeDoseTime(index)"
                class="px-3 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition"
              >
                ลบ
              </button>
            </div>

            <button
              type="button"
              @click="addDoseTime"
              class="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition"
            >
              + เพิ่มเวลา
            </button>
          </div>
        </div>

        <div v-if="error" class="p-3 bg-red-50 text-red-600 rounded-lg">{{ error }}</div>

        <div class="flex gap-4">
          <button
            type="submit"
            :disabled="submitting"
            class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition disabled:opacity-50"
          >
            {{ submitting ? 'กำลังบันทึก...' : 'บันทึก' }}
          </button>
          <router-link
            :to="`/patients/${patientId}/medications`"
            class="px-6 py-2 bg-gray-300 text-gray-800 rounded-lg hover:bg-gray-400 transition"
          >
            ยกเลิก
          </router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { patientMedicationsApi, DoseTime, PatientMedicationCreate } from '../api/patientMedications'

const router = useRouter()
const route = useRoute()
const patientId = Number(route.params.patientId)
const isEditMode = !!route.params.id
const medicationId = route.params.id ? Number(route.params.id) : null

const form = reactive<PatientMedicationCreate>({
  medication_name_th: '',
  strength: '',
  dosage_form: '',
  dose_amount: '',
  quantity_received: undefined,
  frequency_per_day: undefined,
  instruction_th: '',
  start_date: '',
  dose_times: [{ time_of_day: '08:00', meal_type: undefined }],
})

const error = ref<string | null>(null)
const submitting = ref(false)

const addDoseTime = () => {
  form.dose_times!.push({ time_of_day: '08:00', meal_type: undefined })
}

const removeDoseTime = (index: number) => {
  form.dose_times!.splice(index, 1)
}

const submitForm = async () => {
  error.value = null
  submitting.value = true

  try {
    if (isEditMode && medicationId) {
      await patientMedicationsApi.update(patientId, medicationId, form)
    } else {
      await patientMedicationsApi.create(patientId, form as any)
    }
    router.push(`/patients/${patientId}/medications`)
  } catch (e: any) {
    error.value = e.response?.data?.detail || 'เกิดข้อผิดพลาด'
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  if (isEditMode && medicationId) {
    try {
      const response = await patientMedicationsApi.get(patientId, medicationId)
      const data = response.data
      form.medication_name_th = data.medication_name_th
      form.strength = data.strength
      form.dosage_form = data.dosage_form
      form.dose_amount = data.dose_amount
      form.quantity_received = data.quantity_received
      form.frequency_per_day = data.frequency_per_day
      form.instruction_th = data.instruction_th
      form.start_date = data.start_date
      form.dose_times = data.dose_times || [{ time_of_day: '08:00', meal_type: undefined }]
    } catch (e) {
      error.value = 'ไม่สามารถโหลดข้อมูลยา'
    }
  }
})
</script>
