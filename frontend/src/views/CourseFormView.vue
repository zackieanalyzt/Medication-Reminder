<template>
  <div class="max-w-4xl mx-auto">
    <div class="bg-white rounded-lg shadow p-8">
      <h2 class="text-2xl font-bold text-gray-800 mb-6">สร้างแผนการใช้ยาใหม่</h2>

      <form @submit.prevent="submitForm" class="space-y-6">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            ชื่อแผน (ไม่บังคับ)
          </label>
          <input
            v-model="form.course_name_th"
            type="text"
            class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              วันเริ่ม *
            </label>
            <input
              v-model="form.start_date"
              type="date"
              required
              class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              วันสิ้นสุด
            </label>
            <input
              v-model="form.end_date"
              type="date"
              class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            เงื่อนไขการหยุด
          </label>
          <textarea
            v-model="form.stop_condition_th"
            rows="2"
            placeholder="เช่น เมื่อมีการติดเชื้อหายไป"
            class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          ></textarea>
        </div>

        <div class="flex items-center">
          <input
            v-model="form.is_active"
            type="checkbox"
            id="is_active"
            class="w-4 h-4"
          />
          <label for="is_active" class="ml-2 text-gray-700">แผนใช้งาน</label>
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
            :to="`/patients/${patientId}/courses`"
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
import { coursesApi } from '../api/courses'

const router = useRouter()
const route = useRoute()
const patientId = Number(route.params.patientId)

const form = reactive({
  course_name_th: '',
  start_date: new Date().toISOString().split('T')[0],
  end_date: '',
  stop_condition_th: '',
  is_active: true,
})

const error = ref<string | null>(null)
const submitting = ref(false)

const submitForm = async () => {
  error.value = null
  submitting.value = true

  try {
    await coursesApi.create(patientId, form)
    router.push(`/patients/${patientId}/courses`)
  } catch (e: any) {
    error.value = e.response?.data?.error?.message || 'เกิดข้อผิดพลาด'
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  // Set today's date
  form.start_date = new Date().toISOString().split('T')[0]
})
</script>
