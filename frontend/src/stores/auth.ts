import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('idp_token') || '')
  const username = ref(localStorage.getItem('idp_username') || '')

  const isAuthenticated = computed(() => !!token.value)

  async function login(user: string, password: string) {
    const { data } = await authApi.login(user, password)
    token.value = data.access_token
    username.value = user
    localStorage.setItem('idp_token', data.access_token)
    localStorage.setItem('idp_username', user)
  }

  function logout() {
    token.value = ''
    username.value = ''
    localStorage.removeItem('idp_token')
    localStorage.removeItem('idp_username')
  }

  return { token, username, isAuthenticated, login, logout }
})
