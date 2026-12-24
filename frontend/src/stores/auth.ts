import { computed, ref } from 'vue'
import { apiRequest } from '../api/client'
import type { Profile, TokenPair } from '../types/auth'
import { persianError } from '../utils/errors'

// Module-scoped state: deliberately in memory only, never in web storage.
const token = ref<string | null>(null)
const user = ref<Profile | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)

export function useAuth() {
  const isAuthenticated = computed(() => token.value !== null && user.value !== null)
  const isAdmin = computed(() => user.value?.role === 'Admin')

  async function loadProfile(accessToken: string): Promise<void> {
    user.value = await apiRequest<Profile>('/api/v1/auth/me', {
      headers: { Authorization: `Bearer ${accessToken}` },
    })
  }

  async function login(email: string, password: string): Promise<void> {
    loading.value = true
    error.value = null
    try {
      const tokens = await apiRequest<TokenPair>('/api/v1/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      })
      token.value = tokens.access_token
      await loadProfile(tokens.access_token)
    } catch (cause) {
      error.value = persianError(cause)
      throw new Error(error.value)
    } finally {
      loading.value = false
    }
  }

  async function register(email: string, password: string): Promise<void> {
    loading.value = true
    error.value = null
    try {
      await apiRequest<Profile>('/api/v1/auth/register', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      })
      await login(email, password)
    } catch (cause) {
      if (!error.value) error.value = persianError(cause)
      throw new Error(error.value)
    } finally {
      loading.value = false
    }
  }

  async function logout(): Promise<void> {
    const accessToken = token.value
    loading.value = true
    try {
      if (accessToken) {
        await apiRequest<null>('/api/v1/auth/logout', {
          method: 'POST',
          headers: { Authorization: `Bearer ${accessToken}` },
        })
      }
    } catch {
      // The local session is cleared even when the server cannot revoke the family.
    } finally {
      clear()
    }
  }

  function clear(): void {
    token.value = null
    user.value = null
    error.value = null
    loading.value = false
  }

  return { token, user, loading, error, isAuthenticated, isAdmin, login, register, logout, clear }
}
