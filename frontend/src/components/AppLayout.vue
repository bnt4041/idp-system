<template>
  <div class="app-layout">
    <aside class="app-sidebar">
      <h2>📄 IDP System</h2>
      <nav>
        <router-link to="/">Dashboard</router-link>
        <router-link to="/documents">Documentos</router-link>
        <router-link to="/document-types">Tipos documentales</router-link>
        <router-link to="/feedback">Correcciones</router-link>
      </nav>
      <div style="margin-top: auto; padding-top: 1rem; border-top: 1px solid #374151;">
        <small class="text-muted">{{ auth.username }}</small>
        <button class="btn btn-sm btn-secondary" style="margin-top: 0.5rem; width: 100%;" @click="handleLogout">
          Cerrar sesión
        </button>
      </div>
    </aside>
    <main class="app-main">
      <router-view />
    </main>
    <!-- Notifications -->
    <div v-for="n in notifs.notifications" :key="n.id" :class="['notification', n.type]" @click="notifs.remove(n.id)">
      {{ n.message }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'

const auth = useAuthStore()
const notifs = useNotificationStore()
const router = useRouter()

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>
