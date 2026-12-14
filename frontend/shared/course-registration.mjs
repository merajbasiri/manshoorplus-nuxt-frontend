const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
const FIELDS = ['full_name', 'phone', 'course_id', 'session_id', 'preferred_mode', 'city', 'message', 'consent']
export function registrationEnabled(value) { return value === true || value === 'true' }
export function normalizePhone(value) {
  return typeof value === 'string' ? value.replace(/[۰-۹٠-٩]/g, c => String(c.charCodeAt(0) - (c >= '۰' ? 1776 : 1632))).replace(/[ -]/g, '') : ''
}
export function normalizeRegistration(input) {
  if (!input || typeof input !== 'object' || Array.isArray(input) || Object.keys(input).some(k => !FIELDS.includes(k))) return null
  const name = typeof input.full_name === 'string' ? input.full_name.trim().replace(/\s+/gu, ' ') : ''
  const phone = normalizePhone(input.phone)
  const { course_id, session_id, preferred_mode, consent } = input
  if (name.length < 2 || name.length > 100 || !/^09[0-9]{9}$/.test(phone) || typeof course_id !== 'string' || !UUID.test(course_id) || (session_id != null && (typeof session_id !== 'string' || !UUID.test(session_id))) || !['online', 'in_person'].includes(preferred_mode) || consent !== true) return null
  for (const [key, limit] of [['city', 100], ['message', 1500]]) {
    if (input[key] != null && (typeof input[key] !== 'string' || input[key].length > limit)) return null
  }
  return { full_name: name, phone, course_id, session_id: session_id ?? null, preferred_mode, city: input.city?.trim() || null, message: input.message?.trim() || null, consent: true }
}
export function sameRegistrationOrigin(origin, host, protocol, fetchSite) {
  if (!origin || !host || !['http:', 'https:'].includes(protocol) || fetchSite === 'cross-site') return false
  try { const u = new URL(origin); return u.origin === origin && u.origin === new URL(protocol + '//' + host).origin } catch { return false }
}
export function validRegistrationKey(value) { return typeof value === 'string' && UUID.test(value) }
export function registrationReceipt(value) {
  return value && typeof value === 'object' && typeof value.id === 'string' && UUID.test(value.id) && ['new','contacted','interested','paid','no_answer','not_interested','cancelled'].includes(value.status) ? {id: value.id, status: value.status} : null
}
