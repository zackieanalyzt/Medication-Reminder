<template>
  <div class="max-w-2xl mx-auto">
    <div class="bg-white rounded-lg shadow p-8">
      <h2 class="text-2xl font-bold text-gray-800 mb-6">
        {{ isEditMode ? 'แก้ไขผู้ป่วย' : 'เพิ่มผู้ป่วยใหม่' }}
      </h2>

      <form @submit.prevent="submitForm" class="space-y-6">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            ชื่อ-นามสกุล (ภาษาไทย) *
          </label>
          <input
            v-model="form.full_name_th"
            type="text"
            required
            class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">อายุ (ปี)</label>
          <input
            v-model.number="form.age"
            type="number"
            class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">เพศ</label>
          <select
            v-model="form.gender"
            class="w-full px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">-- เลือก --</option>
            <option value="male">ชาย</option>
            <option value="female">หญิง</option>
            <option value="other">อื่น</option>
          </select>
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
            to="/patients"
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
import { patientsApi } from '../api/patients'

const router = useRouter()
const route = useRoute()
const isEditMode = !!route.params.id

const form = reactive({
  full_name_th: '',
  age: undefined as number | undefined,
  gender: '' as 'male' | 'female' | 'other' | '',
})

const error = ref<string | null>(null)
const submitting = ref(false)

const submitForm = async () => {
  error.value = null
  submitting.value = true

  try {
    if (isEditMode) {
      await patientsApi.update(Number(route.params.id), {
        ...form,
        gender: form.gender || undefined,
      } as any)
    } else {
      await patientsApi.create({
        ...form,
        gender: form.gender || undefined,
      } as any)
    }
    router.push('/patients')
  } catch (e: any) {
    error.value = e.response?.data?.error?.message || 'เกิดข้อผิดพลาด'
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  if (isEditMode) {
    try {
      const response = await patientsApi.get(Number(route.params.id))
      Object.assign(form, response.data)
    } catch (e) {
      error.value = 'ไม่สามารถโหลดข้อมูลผู้ป่วย'
    }
  }
})
</script>
