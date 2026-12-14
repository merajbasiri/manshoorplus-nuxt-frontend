export interface AuthUser {
  id: string
  full_name: string
  email: string
  created_at: string
}
export interface AuthCredentials { email: string; password: string }
export interface Registration extends AuthCredentials { full_name: string }
interface AuthResponse { user: AuthUser; expires_in: number }

/** Browser JS sees only user data. Nitro keeps JWTs in HttpOnly cookies and
 * injects Authorization / X-Refresh-Token headers for FastAPI. */
export function useAuth() {
  const user = useState<AuthUser | null>('auth:user', () => null)
  const checked = useState<boolean>('auth:checked', () => false)

  async function fetchUser(force = false): Promise<AuthUser | null> {
    if (checked.value && !force) return user.value
    try {
      // On SSR, request cookies are forwarded through useRequestFetch.
      const requester = import.meta.server ? useRequestFetch() : $fetch
      user.value = await requester<AuthUser>('/api/auth/me')
      checked.value = true
    } catch (error) {
      if ((errorStatus(error)) === 401) { user.value = null; checked.value = true; return null }
      checked.value = false
      throw error
    }
    return user.value
  }

  async function login(credentials: AuthCredentials) {
    const result = await $fetch<AuthResponse>('/api/auth/login', { method: 'POST', body: credentials })
    user.value = result.user
    checked.value = true
    return result.user
  }

  async function register(data: Registration) {
    const result = await $fetch<AuthResponse>('/api/auth/register', { method: 'POST', body: data })
    user.value = result.user
    checked.value = true
    return result.user
  }

  async function refresh() {
    try {
      const result = await $fetch<AuthResponse>('/api/auth/refresh', { method: 'POST' })
      user.value = result.user
      checked.value = true
      return result.user
    } catch (error) {
      if (errorStatus(error) === 401) { user.value = null; checked.value = true }
      // Network failures should not destroy local UI state; the next /me will
      // validate access or retry refresh. Invalid tokens are cleared by Nitro.
      return null
    }
  }

  async function logout() {
    await $fetch('/api/auth/logout', { method: 'POST', retry: 0 })
    user.value = null; checked.value = true
  }

  async function logoutAll() {
    await $fetch('/api/auth/logout-all', {method:'POST',retry:0})
    user.value = null; checked.value = true
  }
  return { user: readonly(user), checked: readonly(checked), fetchUser, login, register, refresh, logout, logoutAll }
}

function errorStatus(error: unknown) {
  const e = error as {statusCode?:number;status?:number}
  return e?.statusCode ?? e?.status
}

export function authErrorMessage(error: unknown): string {
  const e = error as { status?: number; statusCode?: number; data?: { detail?: unknown; data?: { detail?: unknown } } }
  const status = e?.status ?? e?.statusCode
  if (status === 409) return 'این ایمیل قبلاً ثبت شده است.'
  if (status === 401) return 'ایمیل یا رمز عبور صحیح نیست.'
  if (status === 429) return 'تلاش‌های زیادی انجام شده است. کمی بعد دوباره امتحان کنید.'
  if ([502, 503, 504].includes(status ?? 0)) return 'ارتباط با سرور برقرار نشد. کمی بعد تلاش کنید.'
  const detail = e?.data?.detail ?? e?.data?.data?.detail
  if (typeof detail === 'string') return detail
  return 'عملیات انجام نشد. لطفاً دوباره تلاش کنید.'
}
