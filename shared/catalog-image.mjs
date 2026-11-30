export function safeImage(value) {
  if (typeof value !== 'string' || value.length > 2048 || /[\u0000-\u0020\u007f]/.test(value)) return undefined
  if (value.startsWith('/') && !value.startsWith('//') && !value.includes('\\')) return value
  try { const u = new URL(value); if (u.protocol === 'https:' && !u.username && !u.password) return u.href } catch {}
  return undefined
}
