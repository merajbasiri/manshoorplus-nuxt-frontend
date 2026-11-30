/**
 * Manshoor Plus Nuxt 4 / Nitro BFF bridge.
 * Copy to <existing-nuxt-project>/server/api/mp/[...path].ts after checking
 * the frontend's actual routes. Tokens NEVER appear in the JSON response.
 *
 * IMPORTANT: the frontend is not part of this repository; this is a handoff
 * adapter and must be type-checked and tested in the real Nuxt project.
 */
import {
  createError, deleteCookie, getCookie, getQuery, getRequestHeader, getRequestURL,
  getRouterParam, readBody, setCookie, setResponseHeader, setResponseStatus,
  type H3Event,
} from 'h3'
import { useRuntimeConfig } from '#imports'

type User = { id: string; full_name?: string; name?: string; email?: string; role?: string; created_at?: string }
type TokenResponse = {
  user: User
  access_token: string
  refresh_token: string
  expires_in: number
}
type UpstreamOptions = {
  method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'
  body?: Record<string, unknown>
  headers?: Record<string, string>
}
type HttpError = { statusCode?: number; response?: { status?: number } }

const ACCESS_COOKIE = 'mp_access'
const REFRESH_COOKIE = 'mp_refresh'
const COOKIE_PATH = '/' // Required for incoming SSR page requests to carry auth cookies.
const refreshInFlight = new Map<string, Promise<TokenResponse>>()

function fail(code: number, message: string): never {
  throw createError({ statusCode: code, statusMessage: message })
}

function errorStatus(error: unknown): number {
  const err = error as HttpError | null
  return Number(err?.statusCode || err?.response?.status || 0)
}

function setPrivateResponse(event: H3Event) {
  setResponseHeader(event, 'Cache-Control', 'private, no-store, max-age=0')
  setResponseHeader(event, 'Pragma', 'no-cache')
  setResponseHeader(event, 'Vary', 'Cookie')
}

function requireSameOrigin(event: H3Event) {
  // For cookie-authenticated POST/PATCH/DELETE requests, reject cross-origin and
  // origin-less requests. The browser sends Origin for same-origin JSON POST.
  const origin = getRequestHeader(event, 'origin')
  const ownOrigin = getRequestURL(event).origin
  const fetchSite = getRequestHeader(event, 'sec-fetch-site')
  if (!origin || origin !== ownOrigin || fetchSite === 'cross-site') {
    fail(403, 'درخواست از مبدأ معتبر ارسال نشده است')
  }
}

function cookieOptions(event: H3Event, maxAge: number) {
  return {
    path: COOKIE_PATH, httpOnly: true, sameSite: 'lax' as const,
    secure: !import.meta.dev, maxAge,
  }
}

function clearTokens(event: H3Event) {
  const opts = { path: COOKIE_PATH, secure: !import.meta.dev,
    httpOnly: true, sameSite: 'lax' as const }
  deleteCookie(event, ACCESS_COOKIE, opts)
  deleteCookie(event, REFRESH_COOKIE, opts)
}

function saveTokens(event: H3Event, tokens: TokenResponse) {
  const expires = Math.min(900, Math.max(1, Number(tokens.expires_in) || 900))
  const config = useRuntimeConfig(event)
  const configured = Number(config.manshoorRefreshCookieSeconds || 604800)
  const refreshAge = Number.isFinite(configured) && configured > 0
    ? Math.min(Math.floor(configured), 2592000) : 604800
  setCookie(event, ACCESS_COOKIE, tokens.access_token, cookieOptions(event, expires))
  setCookie(event, REFRESH_COOKIE, tokens.refresh_token, cookieOptions(event, refreshAge))
}

function backendOrigin(event: H3Event): string {
  const config = useRuntimeConfig(event)
  const configured = String(config.manshoorBackendOrigin || '')
  let url: URL
  try { url = new URL(configured) } catch { return fail(500, 'تنظیم آدرس بک‌اند وجود ندارد') }
  if ((url.protocol !== 'https:' && !(import.meta.dev && url.protocol === 'http:'))
      || url.pathname !== '/' || url.search || url.hash || url.username || url.password) {
    fail(500, 'آدرس بک‌اند باید فقط Origin معتبر باشد')
  }
  return url.origin
}

async function upstream<T>(event: H3Event, path: string, opts: UpstreamOptions = {}): Promise<T> {
  // All paths below are created in the explicit allow-list; never use a
  // user-provided absolute URL, Host header, or arbitrary target path.
  try {
    return await $fetch<T>(backendOrigin(event) + path, {
      method: opts.method || 'GET',
      body: opts.body,
      headers: { Accept: 'application/json', ...opts.headers },
      retry: 0,
      timeout: 12000,
    })
  } catch (error: unknown) {
    const code = errorStatus(error)
    if ([400, 401, 403, 404, 409, 422, 429, 501].includes(code)) {
      return fail(code, 'درخواست بک‌اند ناموفق بود')
    }
    return fail(502, 'ارتباط با بک‌اند برقرار نشد')
  }
}

async function rotate(event: H3Event, refreshToken: string): Promise<TokenResponse> {
  // Single-flight within one Nitro worker. Distributed multi-instance locking
  // is NOT provided and must be addressed before high-concurrency Production.
  let pending = refreshInFlight.get(refreshToken)
  if (!pending) {
    pending = upstream<TokenResponse>(event, '/auth/refresh', {
      method: 'POST',
      headers: { 'X-Refresh-Token': `Bearer ${refreshToken}` },
    })
    refreshInFlight.set(refreshToken, pending)
  }
  try {
    return await pending
  } finally {
    if (refreshInFlight.get(refreshToken) === pending) refreshInFlight.delete(refreshToken)
  }
}

async function accessRequest<T>(event: H3Event, path: string, opts: UpstreamOptions = {}): Promise<T> {
  let token = getCookie(event, ACCESS_COOKIE)
  const refreshToken = getCookie(event, REFRESH_COOKIE)
  if (!token && !refreshToken) return fail(401, 'ابتدا وارد حساب شوید')
  if (token) {
    try {
      return await upstream<T>(event, path, {
        ...opts, headers: { ...opts.headers, Authorization: `Bearer ${token}` },
      })
    } catch (error: unknown) {
      if (errorStatus(error) !== 401 || !refreshToken) throw error
    }
  }
  if (!refreshToken) return fail(401, 'نشست منقضی شده است')
  const tokens = await rotate(event, refreshToken)
  saveTokens(event, tokens)
  token = tokens.access_token
  return upstream<T>(event, path, {
    ...opts, headers: { ...opts.headers, Authorization: `Bearer ${token}` },
  })
}

async function jsonBody(event: H3Event, maxBytes = 8192): Promise<Record<string, unknown>> {
  const declared = Number(getRequestHeader(event, 'content-length') || 0)
  if (declared > maxBytes) return fail(413, 'حجم درخواست زیاد است')
  const body: unknown = await readBody(event)
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return fail(400, 'بدنه JSON معتبر نیست')
  }
  const actualBytes = new TextEncoder().encode(JSON.stringify(body)).byteLength
  if (actualBytes > maxBytes) return fail(413, 'حجم درخواست زیاد است')
  return body as Record<string, unknown>
}

function safeQuery(event: H3Event, allowed: string[]): string {
  const query = getQuery(event)
  const result = new URLSearchParams()
  for (const key of allowed) {
    const value = query[key]
    if (typeof value === 'string' && value.length <= 150) result.set(key, value)
  }
  const encoded = result.toString()
  return encoded ? `?${encoded}` : ''
}

export default defineEventHandler(async (event) => {
  setPrivateResponse(event)
  const method = event.method.toUpperCase()
  const raw = getRouterParam(event, 'path') || ''
  const parts = raw.split('/').filter(Boolean)
  const path = parts.join('/')

  const isMutating = method === 'POST' || method === 'PATCH' || method === 'DELETE'
  if (isMutating) requireSameOrigin(event)

  // Public catalogue; no auth cookie or credentials forwarded upstream.
  if (method === 'GET' && path === 'courses') {
    return upstream(event, '/api/v1/courses' +
      safeQuery(event, ['mode', 'level', 'q', 'page', 'page_size']))
  }
  if (method === 'GET' && parts[0] === 'courses' && parts.length >= 2) {
    const slug = parts[1]!
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) return fail(400, 'شناسه دوره نامعتبر است')
    const tail = parts.length === 3 && parts[2] === 'sessions' ? '/sessions' : ''
    if ((parts.length !== 2 && !tail)) return fail(404, 'مسیر یافت نشد')
    const query = tail ? safeQuery(event, ['mode', 'city']) : ''
    return upstream(event, `/api/v1/courses/${encodeURIComponent(slug)}${tail}${query}`)
  }

  // Public v2 course catalogue: article-style envelope, filters and details.
  // The legacy /api/mp/courses route above remains unchanged for compatibility.
  if (method === 'GET' && parts[0] === 'v2' && parts[1] === 'courses') {
    setResponseHeader(event, 'Cache-Control', 'public, max-age=30, s-maxage=60, stale-while-revalidate=30')
    setResponseHeader(event, 'Vary', 'Accept-Encoding')
    if (parts.length === 2) {
      return upstream(event, '/api/v2/courses' +
        safeQuery(event, ['page', 'per_page', 'search', 'q', 'level', 'category', 'mode', 'city', 'sort']))
    }
    if (parts.length === 3 && parts[2] === 'filters') {
      return upstream(event, '/api/v2/courses/filters')
    }
    if (parts.length === 3 && parts[2] === 'catalog') {
      return upstream(event, '/api/v2/courses/catalog')
    }
    if (parts.length === 3 || (parts.length === 4 && parts[3] === 'sessions')) {
      const slug = parts[2]!
      if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) return fail(400, 'شناسه دوره نامعتبر است')
      const tail = parts.length === 4 ? '/sessions' : ''
      const query = tail ? safeQuery(event, ['mode', 'city']) : ''
      return upstream(event, `/api/v2/courses/${encodeURIComponent(slug)}${tail}${query}`)
    }
    return fail(404, 'مسیر یافت نشد')
  }

  // Public retrieval-grounded course chatbot: exact route, POST only.
  // Existing Same-Origin protection above applies to this mutation.
  if (method === 'POST' && path === 'chatbot/ask') {
    const payload = await jsonBody(event, 2048)
    if (typeof payload.question !== 'string' || payload.question.trim().length < 3
        || payload.question.length > 300) {
      return fail(400, 'پرسش چت‌بات معتبر نیست')
    }
    return upstream(event, '/api/v1/chatbot/ask', {
      method: 'POST',
      body: { question: payload.question.trim() },
    })
  }

  // Public articles: stable DTO envelope, pagination, details and filter options.
  // Keep older /api/mp/content routes unchanged for existing CMS pages.
  if (method === 'GET' && path === 'articles') {
    return upstream(event, '/api/v1/articles' +
      safeQuery(event, ['page', 'per_page', 'locale', 'search', 'q', 'category',
        'tag', 'featured', 'sort']))
  }
  if (method === 'GET' && path === 'articles/filters') {
    return upstream(event, '/api/v1/articles/filters' + safeQuery(event, ['locale']))
  }
  if (method === 'GET' && parts[0] === 'articles' && parts.length === 2) {
    const slug = parts[1]!
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
      return fail(400, 'شناسه مقاله نامعتبر است')
    }
    return upstream(event, `/api/v1/articles/${encodeURIComponent(slug)}` +
      safeQuery(event, ['locale']))
  }

  // Public CMS: only published content is returned by FastAPI. No JWT is forwarded.
  if (method === 'GET' && path === 'content') {
    setResponseHeader(event, 'Cache-Control', 'public, max-age=30, s-maxage=60, stale-while-revalidate=30')
    setResponseHeader(event, 'Vary', 'Accept-Encoding')
    return upstream(event, '/api/v1/content' +
      safeQuery(event, ['content_type', 'locale', 'q', 'featured', 'category', 'tag', 'sort', 'page', 'page_size']))
  }
  if (method === 'GET' && path === 'content/article-filters') {
    return upstream(event, '/api/v1/content/article-filters' +
      safeQuery(event, ['locale']))
  }
  if (method === 'GET' && parts[0] === 'content' && parts.length === 3) {
    const allowedTypes = ['about', 'banner', 'faq', 'article', 'instructor']
    const contentType = parts[1]!
    const slug = parts[2]!
    if (!allowedTypes.includes(contentType) || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
      return fail(400, 'شناسه محتوای نامعتبر است')
    }
    setResponseHeader(event, 'Cache-Control', 'public, max-age=30, s-maxage=60, stale-while-revalidate=30')
    setResponseHeader(event, 'Vary', 'Accept-Encoding')
    return upstream(event, `/api/v1/content/${contentType}/${encodeURIComponent(slug)}` +
      safeQuery(event, ['locale']))
  }

  // Auth endpoints: browser sees only user and expiry, never JWT values.
  if (method === 'POST' && (path === 'auth/login' || path === 'auth/admin-login'
      || path === 'auth/register')) {
    const body = await jsonBody(event)
    const target = path === 'auth/admin-login' ? '/api/v1/admin/auth/login'
      : path === 'auth/register' ? '/auth/register' : '/auth/login'
    const input = path === 'auth/register'
      ? { email: body.email, password: body.password, full_name: body.full_name }
      : { email: body.email, password: body.password }
    const tokens = await upstream<TokenResponse>(event, target, { method: 'POST', body: input })
    saveTokens(event, tokens)
    if (path === 'auth/register') setResponseStatus(event, 201)
    return { user: tokens.user, expires_in: tokens.expires_in }
  }

  if (method === 'POST' && path === 'auth/refresh') {
    const token = getCookie(event, REFRESH_COOKIE)
    if (!token) return fail(401, 'نشست یافت نشد')
    const tokens = await rotate(event, token)
    saveTokens(event, tokens)
    return { user: tokens.user, expires_in: tokens.expires_in }
  }
  if (method === 'GET' && path === 'auth/me') {
    return accessRequest<User>(event, '/auth/me')
  }
  if (method === 'GET' && path === 'auth/admin-me') {
    return accessRequest<User>(event, '/api/v1/admin/auth/me')
  }
  if (method === 'GET' && path === 'auth/sessions') {
    return accessRequest(event, '/auth/sessions')
  }
  if (method === 'DELETE' && parts[0] === 'auth' && parts[1] === 'sessions'
      && parts.length === 3) {
    const sessionId = parts[2]!
    if (!/^[0-9a-fA-F-]{36}$/.test(sessionId)) return fail(400, 'شناسه نشست نامعتبر است')
    await accessRequest(event, `/auth/sessions/${encodeURIComponent(sessionId)}`,
      { method: 'DELETE' })
    setResponseStatus(event, 204)
    return null
  }
  if (method === 'POST' && path === 'auth/logout-all') {
    await accessRequest(event, '/auth/logout-all', { method: 'POST' })
    clearTokens(event)
    setResponseStatus(event, 204)
    return null
  }
  if (method === 'POST' && path === 'auth/logout') {
    const token = getCookie(event, REFRESH_COOKIE)
    try {
      if (token) await upstream(event, '/auth/logout', {
        method: 'POST', headers: { 'X-Refresh-Token': `Bearer ${token}` },
      })
    } catch {
      // Always delete local cookies even if the token has expired/revoked.
      // The backend itself has its own session expiry / invalidation.
    }
    clearTokens(event)
    setResponseStatus(event, 204)
    return null
  }

  // CMS administration is additionally protected by FastAPI admin_identity.
  if (parts[0] === 'admin' && parts[1] === 'content') {
    if (parts.length === 2 && method === 'GET') {
      return accessRequest(event, '/api/v1/admin/content' +
        safeQuery(event, ['content_type', 'locale', 'status', 'q', 'include_deleted', 'page', 'page_size']))
    }
    if (parts.length === 2 && method === 'POST') {
      return accessRequest(event, '/api/v1/admin/content', {
        method: 'POST', body: await jsonBody(event, 220 * 1024),
      })
    }
    if (parts.length === 3 || parts.length === 4) {
      const contentId = parts[2]!
      if (!/^[0-9a-fA-F-]{36}$/.test(contentId)) return fail(400, 'شناسه محتوا نامعتبر است')
      if (parts.length === 4 && parts[3] === 'revisions' && method === 'GET') {
        return accessRequest(event, `/api/v1/admin/content/${contentId}/revisions` +
          safeQuery(event, ['page', 'page_size']))
      }
      if (parts.length === 4 && parts[3] === 'restore' && method === 'POST') {
        return accessRequest(event, `/api/v1/admin/content/${contentId}/restore`, { method: 'POST' })
      }
      if (parts.length === 3 && method === 'GET') {
        return accessRequest(event, `/api/v1/admin/content/${contentId}`)
      }
      if (parts.length === 3 && method === 'PATCH') {
        return accessRequest(event, `/api/v1/admin/content/${contentId}`, {
          method: 'PATCH', body: await jsonBody(event, 220 * 1024),
        })
      }
      if (parts.length === 3 && method === 'DELETE') {
        await accessRequest(event, `/api/v1/admin/content/${contentId}`, { method: 'DELETE' })
        setResponseStatus(event, 204)
        return null
      }
    }
  }
  return fail(404, 'این مسیر در رابط Nuxt مجاز نیست')
})
