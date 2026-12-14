import { normalizePhone, validRegistrationKey } from './course-registration.mjs'
const subjects = ['support', 'consulting', 'technical', 'other']
export function normalizeContact(input) {
  if (!input || typeof input !== 'object' || Array.isArray(input) || Object.keys(input).some(k => !['full_name','email','phone','subject','message','consent'].includes(k))) return null
  const name = typeof input.full_name === 'string' ? input.full_name.trim() : ''
  const email = typeof input.email === 'string' ? input.email.trim() : input.email
  const phone = normalizePhone(input.phone)
  const message = typeof input.message === 'string' ? input.message.trim() : ''
  if (name.length < 2 || name.length > 100 || name.includes('\0') || !/^09[0-9]{9}$/.test(phone) || !subjects.includes(input.subject) || message.length < 10 || message.length > 2000 || message.includes('\0') || input.consent !== true) return null
  if (email != null && email !== '' && (typeof email !== 'string' || email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email))) return null
  return {full_name:name,email:email || null,phone,subject:input.subject,message,consent:true}
}
export function contactReceipt(value) {
  return value && typeof value === 'object' && validRegistrationKey(value.id) ? {id:value.id} : null
}
