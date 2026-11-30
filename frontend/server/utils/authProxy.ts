import { createHash } from 'node:crypto'
import {
  createError, deleteCookie, getCookie, getRequestHeader, readBody,
  setCookie, setResponseHeader,
} from 'h3'
import type { H3Event } from 'h3'

type AuthUser = {
  id: string
  full_name: string
  email: string
  created_at: string
}
type TokenResponse = {
  user: AuthUser
  access_token: string
  refresh_token: string
  token_type: 'bearer'
  expires_in: number
}

const ACCESS_AGE = 15 * 60
const REFRESH_AGE = 7 * 24 * 60 * 60 // Browser cap; API's session expiry is authoritative.
const pendingRefreshes = new Map<string, Promise<TokenResponse>>()

function cookies(event: H3Event) {
  const secure = String(useRuntimeConfig(event).authCookieSecure) === 'true'
  const name = (suffix: string) => `${secure ? '__Host-' : ''}mp_${suffix}`
  return { secure, access: name('access'), refresh: name('refresh') }
}

function applyNoStore(event: H3Event) {
  setResponseHeader(event, 'Cache-Control', 'no-store')
}

function saveTokens(event: H3Event, tokens: TokenResponse) {
  const names = cookies(event)
  const options = { httpOnly: true, secure: names.secure, sameSite: 'lax' as const, path: '/' }
  setCookie(event, names.access, tokens.access_token, { ...options, maxAge: ACCESS_AGE })
  setCookie(event, names.refresh, tokens.refresh_token, { ...options, maxAge: REFRESH_AGE })
  // Dispose of the old opaque session cookie from the previous backend version.
  deleteCookie(event, 'manshoor_session', { path: '/' })
}

function clearTokens(event: H3Event) {
  const names = cookies(event)
  const options = { path: '/', secure: names.secure, httpOnly: true, sameSite: 'lax' as const }
  deleteCookie(event, names.access, options)
  deleteCookie(event, names.refresh, options)
  deleteCookie(event, 'manshoor_session', { path: '/' })
}

function assertSameOrigin(event: H3Event) {
  // Cookie-authenticated mutations must not accept cross-site browser requests.
  if (getRequestHeader(event, 'sec-fetch-site') === 'cross-site') {
    throw createError({ statusCode: 403, statusMessage: 'درخواست غیرمجاز است' })
  }
  const origin = getRequestHeader(event, 'origin')
  if (origin) {
    const host = getRequestHeader(event, 'host')
    let originHost: string
    try { originHost = new URL(origin).host } catch {
      throw createError({ statusCode: 403, statusMessage: 'مبدأ نامعتبر است' })
    }
    if (!host || originHost.toLowerCase() !== host.toLowerCase()) {
      throw createError({ statusCode: 403, statusMessage: 'مبدأ درخواست مجاز نیست' })
    }
  }
}

async function upstream<T>(
  event: H3Event,
  path: 'login' | 'register' | 'me' | 'refresh' | 'logout',
  options: { method?: 'GET' | 'POST', body?: unknown, access?: string, refresh?: string } = {},
): Promise<T> {
  // Fixed server-owned paths: the browser cannot select the upstream URL.
  const base = useRuntimeConfig(event).authApiBase.replace(/\/$/, '')
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (options.body !== undefined) headers['Content-Type'] = 'application/json'
  if (options.access) headers.Authorization = `Bearer ${options.access}`
  if (options.refresh) headers['X-Refresh-Token'] = `Bearer ${options.refresh}`
  let response: Response
  try {
    response = await fetch(`${base}/auth/${path}`, {
      method: options.method ?? 'GET', headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
      redirect: 'error', cache: 'no-store', signal: AbortSignal.timeout(8000),
    })
  } catch {
    throw createError({ statusCode: 502, statusMessage: 'ارتباط با سرویس احراز هویت برقرار نشد' })
  }
  if (!response.ok) {
    const json = await response.json().catch(() => ({})) as { detail?: unknown }
    throw createError({
      statusCode: response.status,
      statusMessage: 'Authentication request failed',
      data: { detail: typeof json.detail === 'string' ? json.detail : 'درخواست ناموفق بود' },
    })
  }
  return response.status === 204 ? undefined as T : await response.json() as T
}

async function renewTokens(event: H3Event): Promise<TokenResponse> {
  const refreshToken = getCookie(event, cookies(event).refresh)
  if (!refreshToken) {
    clearTokens(event)
    throw createError({ statusCode: 401, statusMessage: 'لطفاً وارد حساب شوید' })
  }
  // Deduplicate refreshes in this Nitro worker so simultaneous requests do not
  // reuse a rotated refresh token. Multi-worker deployment also needs coordination.
  const hash = createHash('sha256').update(refreshToken).digest('hex')
  let task = pendingRefreshes.get(hash)
  if (!task) {
    task = upstream<TokenResponse>(event, 'refresh', { method: 'POST', refresh: refreshToken })
    pendingRefreshes.set(hash, task)
    void task.finally(() => { pendingRefreshes.delete(hash) }).catch(() => {})
  }
  try {
    const tokens = await task
    saveTokens(event, tokens)
    return tokens
  } catch (error) {
    clearTokens(event)
    throw error
  }
}

/** Called only from explicit Nuxt server routes, never directly by the browser. */
export async function authLoginOrRegister(event: H3Event, path: 'login' | 'register') {
  assertSameOrigin(event)
  applyNoStore(event)
  const body = await readBody(event)
  const tokens = await upstream<TokenResponse>(event, path, { method: 'POST', body })
  saveTokens(event, tokens)
  return { user: tokens.user, expires_in: tokens.expires_in }
}

export async function authMe(event: H3Event) {
  applyNoStore(event)
  const access = getCookie(event, cookies(event).access)
  if (access) {
    try {
      return await upstream<AuthUser>(event, 'me', { access })
    } catch (error) {
      // Don't conceal a network/server error as expired auth.
      if ((error as { statusCode?: number }).statusCode !== 401) throw error
    }
  }
  const tokens = await renewTokens(event)
  return await upstream<AuthUser>(event, 'me', { access: tokens.access_token })
}

export async function authRefresh(event: H3Event) {
  assertSameOrigin(event)
  applyNoStore(event)
  const tokens = await renewTokens(event)
  return { user: tokens.user, expires_in: tokens.expires_in }
}

export async function authLogout(event: H3Event) {
  assertSameOrigin(event)
  applyNoStore(event)
  const refresh = getCookie(event, cookies(event).refresh)
  try {
    if (refresh) await upstream<void>(event, 'logout', { method: 'POST', refresh })
  } finally {
    clearTokens(event)
  }
  // HTTP 204 response in the server route handler.
}
