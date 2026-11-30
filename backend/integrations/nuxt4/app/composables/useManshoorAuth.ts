/**
 * Example Nuxt 4 client-side state for the Manshoor Plus Nitro BFF.
 * Does not store access/refresh JWTs in JavaScript, Pinia, or localStorage.
 * Copy into the real frontend only after checking existing auth stores.
 */
type ManshoorUser = {
  id: string
  email?: string
  full_name?: string
  name?: string
  role?: string
  created_at?: string
}

export function useManshoorAuth() {
  const user = useState<ManshoorUser | null>('mp-user', () => null)
  const pending = useState<boolean>('mp-auth-pending', () => false)
  const error = useState<string | null>('mp-auth-error', () => null)

  async function load(): Promise<void> {
    pending.value = true
    error.value = null
    try {
      user.value = await $fetch<ManshoorUser>('/api/mp/auth/me')
    } catch (err: unknown) {
      user.value = null
      const status = (err as { statusCode?: number; response?: { status?: number } })?.statusCode
        || (err as { response?: { status?: number } })?.response?.status
      if (status !== 401) error.value = 'دریافت اطلاعات حساب امکان‌پذیر نیست'
    } finally {
      pending.value = false
    }
  }

  async function login(email: string, password: string, isStaff = false): Promise<void> {
    pending.value = true
    error.value = null
    try {
      const result = await $fetch<{ user: ManshoorUser; expires_in: number }>(
        isStaff ? '/api/mp/auth/admin-login' : '/api/mp/auth/login',
        { method: 'POST', body: { email, password } },
      )
      user.value = result.user
    } catch {
      user.value = null
      error.value = 'ورود ناموفق بود؛ اطلاعات حساب را بررسی کنید'
      throw new Error(error.value)
    } finally {
      pending.value = false
    }
  }

  async function logout(): Promise<void> {
    pending.value = true
    try {
      await $fetch('/api/mp/auth/logout', { method: 'POST' })
    } finally {
      user.value = null
      pending.value = false
    }
  }

  return { user: readonly(user), pending: readonly(pending),
           error: readonly(error), load, login, logout }
}
