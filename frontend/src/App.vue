<template>
  <div class="flex h-screen bg-gray-50">
    <!-- Sidebar -->
    <aside class="w-64 bg-white shadow-md">
      <div class="p-6">
        <h1 class="text-2xl font-bold text-blue-600">💊 ยาของฉัน</h1>
      </div>
      <nav class="mt-6">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="block px-6 py-3 text-gray-700 hover:bg-blue-50 hover:text-blue-600 transition"
          :class="{ 'bg-blue-50 text-blue-600 border-r-4 border-blue-600': $route.path.startsWith(item.path) }"
        >
          {{ item.label }}
        </router-link>
      </nav>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 overflow-auto">
      <header class="bg-white shadow-sm p-6 border-b">
        <h2 class="text-xl font-semibold text-gray-800">
          {{ currentPageTitle }}
        </h2>
      </header>
      <div class="p-6">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const navItems = [
  { path: '/', label: '🏠 หน้าแรก' },
  { path: '/patients', label: '👥 ผู้ป่วย' },
  { path: '/medications', label: '💊 ยา' },
]

const currentPageTitle = computed(() => {
  const item = navItems.find(i => route.path.startsWith(i.path))
  return item?.label || 'ระบบติดตามการใช้ยา'
})
</script>
