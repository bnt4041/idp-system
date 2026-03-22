import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
  },
  {
    path: '/',
    component: () => import('@/components/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'dashboard', component: () => import('@/views/DashboardView.vue') },
      { path: 'documents', name: 'documents', component: () => import('@/views/DocumentsView.vue') },
      { path: 'documents/:id', name: 'document-detail', component: () => import('@/views/DocumentDetailView.vue'), props: true },
      { path: 'document-types', name: 'document-types', component: () => import('@/views/DocumentTypesView.vue') },
      { path: 'document-types/:id/edit', name: 'document-type-edit', component: () => import('@/views/DocumentTypeEditView.vue'), props: true },
      { path: 'document-types/:id/fields', name: 'field-definitions', component: () => import('@/views/FieldDefinitionsView.vue'), props: true },
      { path: 'feedback', name: 'feedback', component: () => import('@/views/FeedbackView.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: 'login' }
  }
})

export default router
