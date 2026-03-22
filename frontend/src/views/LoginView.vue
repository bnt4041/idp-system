<template>
  <div class="login-container">
    <div class="login-box card">
      <h2 style="text-align: center; margin-bottom: 1.5rem;">📄 IDP System</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>Usuario</label>
          <input v-model="username" type="text" class="form-control" required autocomplete="username" />
        </div>
        <div class="form-group">
          <label>Contraseña</label>
          <input v-model="password" type="password" class="form-control" required autocomplete="current-password" />
        </div>
        <p v-if="error" style="color: var(--danger); font-size: 0.85rem; margin-bottom: 0.5rem;">{{ error }}</p>
        <button type="submit" class="btn btn-primary" style="width: 100%;" :disabled="loading">
          {{ loading ? 'Entrando...' : 'Entrar' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    await auth.login(username.value, password.value)
    router.push('/')
  } catch (e: any) {
    error.value = e.response?.data?.detail || 'Credenciales incorrectas'
  } finally {
    loading.value = false
  }
}
</script>
