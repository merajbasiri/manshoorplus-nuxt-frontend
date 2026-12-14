import { registrationEnabled, sameRegistrationOrigin, validRegistrationKey } from '~~/shared/course-registration.mjs'
import { normalizeContact, contactReceipt } from '~~/shared/contact-form.mjs'

export default defineEventHandler(async (event) => {
  setResponseHeader(event, 'Cache-Control', 'private, no-store')
  const config = useRuntimeConfig(event)
  if (!registrationEnabled(config.public.contactFormEnabled)) throw createError({ statusCode: 404 })
  // The trusted Nginx gateway overwrites X-Forwarded-Proto; direct local development uses request protocol.
  const forwarded = getRequestHeader(event, 'x-forwarded-proto')
  const protocol = forwarded ? forwarded + ':' : getRequestURL(event).protocol
  if (!sameRegistrationOrigin(getRequestHeader(event, 'origin'), getRequestHeader(event, 'host'), protocol, getRequestHeader(event, 'sec-fetch-site'))) throw createError({ statusCode: 403 })
  if (getRequestHeader(event, 'content-type')?.split(';')[0]?.trim().toLowerCase() !== 'application/json') throw createError({ statusCode: 415 })
  const size = Number(getRequestHeader(event, 'content-length'))
  if (!Number.isSafeInteger(size) || size < 1 || size > 12288) throw createError({ statusCode: 413 })
  const key = getRequestHeader(event, 'idempotency-key')
  if (!key || !validRegistrationKey(key)) throw createError({ statusCode: 400, statusMessage: 'Invalid idempotency key' })
  const raw = await readRawBody(event)
  if (!raw || Buffer.byteLength(raw) > 12288) throw createError({ statusCode: 413 })
  let input: unknown
  try { input = JSON.parse(raw) } catch { throw createError({ statusCode: 400 }) }
  const payload = normalizeContact(input)
  if (!payload) throw createError({ statusCode: 422 })
  const base = String(config.authApiBase).replace(/\/+$/, '')
  try {
    const target = new URL(base)
    if (target.username || target.password || target.search || target.hash || target.pathname !== '/' || (target.protocol !== 'https:' && !(target.protocol === 'http:' && (['localhost','127.0.0.1'].includes(target.hostname) || target.origin === 'http://backend:8000')))) throw new Error()
  } catch { throw createError({ statusCode: 500, statusMessage: 'Invalid backend configuration' }) }
  let response: Response
  try {
    response = await fetch(base + '/api/v1/contact', {
      method: 'POST', headers: { Accept: 'application/json', 'Content-Type': 'application/json', 'Idempotency-Key': key },
      body: JSON.stringify(payload), redirect: 'error', signal: AbortSignal.timeout(12000),
    })
  } catch { throw createError({ statusCode: 502, statusMessage: 'Contact service unavailable' }) }
  if (!response.ok) {
    await response.body?.cancel().catch(() => {})
    throw createError({ statusCode: [400,404,409,422,429].includes(response.status) ? response.status : 502, statusMessage: 'Contact request failed' })
  }
  if (response.status !== 201 || !response.headers.get('content-type')?.includes('application/json') || !response.body) {
    await response.body?.cancel().catch(() => {})
    throw createError({ statusCode: 502 })
  }
  const reader = response.body.getReader()
  const chunks: Uint8Array[] = []
  let length = 0
  try {
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      length += value.byteLength
      if (length > 8192) throw new Error()
      chunks.push(value)
    }
  } catch { throw createError({ statusCode: 502 }) }
  finally { await reader.cancel().catch(() => {}) }
  let receipt
  try { receipt = contactReceipt(JSON.parse(Buffer.concat(chunks).toString('utf8'))) }
  catch { throw createError({ statusCode: 502 }) }
  if (!receipt) throw createError({ statusCode: 502 })
  setResponseStatus(event, 201)
  return receipt
})
