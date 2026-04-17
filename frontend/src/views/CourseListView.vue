<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <h2 class="text-2xl font-bold text-gray-800">แผนการใช้ยา</h2>
      <router-link
        :to="`/patients/${patientId}/courses/new`"
        class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
      >
        + เพิ่มแผนใหม่
      </router-link>
    </div>

    <div v-if="loading" class="text-center text-gray-500">กำลังโหลด...</div>

    <div v-else-if="error" class="p-4 bg-red-50 text-red-600 rounded-lg">
      {{ error }}
    </div>

    <div v-else-if="courses.length === 0" class="text-center text-gray-500">
      ไม่มีแผนการใช้ยา
    </div>

    <div v-else class="space-y-2">
      <div
        v-for="course in courses"
        :key="course.id"
        class="bg-white p-6 rounded-lg shadow"
      >
        <div class="flex justify-between items-start mb-4">
          <div>
            <h3 class="text-lg font-semibold text-gray-800">{{ course.course_name_th || 'แผนการใช้ยา' }}</h3>
            <p class="text-sm text-gray-500">
              เริ่ม: {{ course.start_date }} {{ course.end_date ? `- สิ้นสุด: ${course.end_date}` : '(ยังไม่หยุด)' }}
            </p>
          </div>
          <div class="space-x-2">
            <button
              @click="deleteCourse(course.id)"
              class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition"
            >
              ลบ
            </button>
          </div>
        </div>

        <div class="bg-gray-50 p-4 rounded">
          <h4 class="font-semibold text-gray-700 mb-2">รายการยา ({{ course.course_items?.length || 0 }})</h4>
          <ul class="space-y-2">
            <li v-for="item in course.course_items" :key="item.id" class="text-sm text-gray-600">
              ✓ {{ item.medication_id }} - {{ item.administration_method_th }}
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { coursesApi, type MedicationCourse } from '../api/courses'

const route = useRoute()
const patientId = Number(route.params.id)

const courses = ref<MedicationCourse[]>([])
const loading = ref(false)
const error = ref<string | null>(null)

const fetchCourses = async () => {
  loading.value = true
  try {
    const response = await coursesApi.listByPatient(patientId)
    courses.value = response.data.data
  } catch (e: any) {
    error.value = 'ไม่สามารถโหลดแผนการใช้ยา'
  } finally {
    loading.value = false
  }
}

const deleteCourse = async (id: number) => {
  if (!confirm('ยืนยันการลบแผน?')) return
  try {
    await coursesApi.delete(id)
    await fetchCourses()
  } catch (e) {
    error.value = 'ไม่สามารถลบแผน'
  }
}

onMounted(fetchCourses)
</script>
