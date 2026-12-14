import { sameRegistrationOrigin } from './course-registration.mjs'
export function authMutationOrigin(origin, host, protocol, fetchSite) {
  return sameRegistrationOrigin(origin, host, protocol, fetchSite)
}
export function safeAuthRedirect(value) {
  if (typeof value !== 'string' || value.length > 2048 || !value.startsWith('/') || value.startsWith('//') || /[\\\u0000-\u0020\u007f]/u.test(value)) return '/account'
  try {
    const url = new URL(value, 'https://local.invalid')
    const decoded = decodeURIComponent(url.pathname)
    if (url.origin !== 'https://local.invalid' || decoded.startsWith('//') || /[\\\u0000-\u0020\u007f]/u.test(decoded) || /^\/auth(?:\/|$)/i.test(decoded)) return '/account'
    return url.pathname + url.search + url.hash
  } catch { return '/account' }
}
export function shouldClearRefresh(status) { return status === 401 }
export function sessionIdValid(value) { return typeof value === 'string' && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(value) }
