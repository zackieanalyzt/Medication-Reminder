<template>
  <div class="space-y-6">
    <div class="flex justify-between items-center">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="ค้นหาชื่อยา..."
        class="px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
      />
      <router-link
        to="/medications/new"
        class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
      >
        + เพิ่มยาใหม่
      </router-link>
    </div>

    <div v-if="loading" class="text-center text-gray-500">กำลังโหลด...</div>

    <div v-else-if="error" class="p-4 bg-red-50 text-red-600 rounded-lg">
      {{ error }}
    </div>

    <div v-else-if="filteredMeds.length === 0" class="text-center text-gray-500">
      ไม่พบยา
    </div>

    <div v-else class="space-y-2">
      <div
        v-for="med in filteredMeds"
        :key="med.id"
        class="bg-white p-4 rounded-lg shadow hover:shadow-md transition flex justify-between items-center"
      >
        <div>
          <h3 class="text-lg font-semibold text-gray-800">{{ med.name_th }}</h3>
          <p class="text-sm text-gray-500">
            {{ med.strength || '' }} {{ med.dosage_form || '' }} | {{ med.unit || '' }}
          </p>
        </div>
        <div class="space-x-2">
          <router-link
            :to="`/medications/${med.id}/edit`"
            class="px-4 py-2 bg-yellow-600 text-white rounded hover:bg-yellow-700 transition inline-block"
          >
            แก้ไข
          </router-link>
          <button
            @click="deleteMed(med.id)"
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
import { medicationsApi, type Medication } from '../api/medications'

const medications = ref<Medication[]>([])
const searchQuery = ref('')
const loading = ref(false)
const error = ref<string | null>(null)

const filteredMeds = computed(() =>
  medications.value.filter(m =>
    m.name_th.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
)

const fetchMeds = async () => {
  loading.value = true
  try {
    const response = await medicationsApi.list()
    medications.value = response.data.data
  } catch (e: any) {
    error.value = e.response?.data?.error?.message || 'ไม่สามารถโหลดข้อมูลได้'
  } finally {
    loading.value = false
  }
}

const deleteMed = async (id: number) => {
  if (!confirm('ยืนยันการลบยา?')) return
  try {
    await medicationsApi.delete(id)
    await fetchMeds()
  } catch (e: any) {
    error.value = 'ไม่สามารถลบยาได้'
  }
}

onMounted(fetchMeds)
</script>
