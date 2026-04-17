import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import PatientListView from '../views/PatientListView.vue'
import PatientFormView from '../views/PatientFormView.vue'
import PatientMedicationsView from '../views/PatientMedicationsView.vue'
import MedicationFormView from '../views/MedicationFormView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HomeView },
    { path: '/patients', component: PatientListView },
    { path: '/patients/new', component: PatientFormView },
    { path: '/patients/:id/edit', component: PatientFormView },
    { path: '/patients/:patientId/medications', component: PatientMedicationsView },
    { path: '/patients/:patientId/medications/new', component: MedicationFormView },
    { path: '/patients/:patientId/medications/:id/edit', component: MedicationFormView },
  ]
})

export default router
