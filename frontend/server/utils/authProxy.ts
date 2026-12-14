import { createHash } from 'node:crypto'
import {
  createError, deleteCookie, getCookie, getRequestHeader, getRequestURL, getRouterParam, readRawBody,
  setCookie, setResponseHeader,
} from 'h3'
import type { H3Event } from 'h3'
import { authMutationOrigin, shouldClearRefresh, sessionIdValid } from '~~/shared/auth-safety.mjs'
import { registrationEnabled } from '~~/shared/course-registration.mjs'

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
  const forwarded = getRequestHeader(event, 'x-forwarded-proto')
  const protocol = forwarded ? forwarded + ':' : getRequestURL(event).protocol
  if (!authMutationOrigin(getRequestHeader(event, 'origin'), getRequestHeader(event, 'host'), protocol, getRequestHeader(event, 'sec-fetch-site'))) throw createError({ statusCode: 403, statusMessage: 'Invalid origin' })
}

async function upstream<T>(
  event: H3Event,
  path: 'login' | 'register' | 'me' | 'refresh' | 'logout' | 'sessions' | 'logout-all' | `sessions/${string}`,
  options: { method?: 'GET' | 'POST' | 'DELETE', body?: unknown, access?: string, refresh?: string } = {},
): Promise<T> {
  // Fixed server-owned paths: the browser cannot select the upstream URL.
  const base = String(useRuntimeConfig(event).authApiBase).replace(/\/+$/, '')
  try {
    const target = new URL(base)
    if (target.username || target.password || target.search || target.hash || target.pathname !== '/' || (target.protocol !== 'https:' && !(target.protocol === 'http:' && (['localhost','127.0.0.1'].includes(target.hostname) || target.origin === 'http://backend:8000')))) throw new Error()
  } catch { throw createError({ statusCode: 500, statusMessage: 'Invalid backend configuration' }) }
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
    if (shouldClearRefresh((error as {statusCode?:number}).statusCode)) clearTokens(event)
    throw error
  }
}

/** Called only from explicit Nuxt server routes, never directly by the browser. */
export async function authLoginOrRegister(event: H3Event, path: 'login' | 'register') {
  assertSameOrigin(event)
  applyNoStore(event)
  if (getRequestHeader(event, 'content-type')?.split(';')[0]?.trim().toLowerCase() !== 'application/json') throw createError({statusCode:415})
  const length = Number(getRequestHeader(event, 'content-length'))
  if (!Number.isSafeInteger(length) || length < 1 || length > 8192) throw createError({statusCode:413})
  const raw = await readRawBody(event)
  if (!raw || Buffer.byteLength(raw) > 8192) throw createError({statusCode:413})
  let input: unknown
  try { input = JSON.parse(raw) } catch { throw createError({statusCode:400}) }
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw createError({statusCode:422})
  const data = input as Record<string, unknown>
  const fields = path === 'register' ? ['email','password','full_name'] : ['email','password']
  if (Object.keys(data).some(k => !fields.includes(k)) || fields.some(k => typeof data[k] !== 'string')) throw createError({statusCode:422})
  const body = Object.fromEntries(fields.map(k => [k, data[k]]))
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
  } catch (error) {
    if ((error as {statusCode?:number}).statusCode !== 401) throw error
  }
  clearTokens(event)
  // HTTP 204 response in the server route handler.
}

type SessionRecord = { id: string; created_at: string; expires_at: string; current: boolean }
function requireSessionFeature(event: H3Event) {
  applyNoStore(event)
  if (!registrationEnabled(useRuntimeConfig(event).public.authSessionsEnabled)) throw createError({statusCode:404})
}
async function withAccess<T>(event: H3Event, operation: (access: string) => Promise<T>): Promise<T> {
  const access = getCookie(event, cookies(event).access)
  if (access) {
    try { return await operation(access) }
    catch (error) { if ((error as {statusCode?:number}).statusCode !== 401) throw error }
  }
  const tokens = await renewTokens(event)
  return operation(tokens.access_token)
}
export async function authSessions(event: H3Event) {
  requireSessionFeature(event)
  const result = await withAccess(event, access => upstream<{items:SessionRecord[]}>(event,'sessions',{access}))
  if (!Array.isArray(result?.items) || result.items.some(s => !sessionIdValid(s?.id) || typeof s.created_at !== 'string' || typeof s.expires_at !== 'string' || typeof s.current !== 'boolean')) throw createError({statusCode:502})
  return {items:result.items.map(s => ({id:s.id,created_at:s.created_at,expires_at:s.expires_at,current:s.current}))}
}
export async function authRevokeSession(event: H3Event) {
  requireSessionFeature(event)
  assertSameOrigin(event)
  const id = getRouterParam(event,'id')
  if (!sessionIdValid(id)) throw createError({statusCode:404})
  await withAccess(event, access => upstream<void>(event,`sessions/${id}`,{method:'DELETE',access}))
}
export async function authLogoutAll(event: H3Event) {
  requireSessionFeature(event)
  assertSameOrigin(event)
  await withAccess(event, access => upstream<void>(event,'logout-all',{method:'POST',access}))
  clearTokens(event)
}
