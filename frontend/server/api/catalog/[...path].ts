import { catalogRoute, validQuestion } from '../../utils/catalog-route.mjs'
export default defineEventHandler(async (event) => {
  setResponseHeader(event, 'Cache-Control', 'no-store')
  const method = getMethod(event)
  const resource = getRouterParam(event, 'path') || ''
  const path = catalogRoute(resource, method, getQuery(event))
  if (!path) throw createError({ statusCode: 400, statusMessage: 'Invalid catalog request' })
  let body: string | undefined
  if (method === 'POST') {
    const origin = getRequestHeader(event, 'origin')
    const host = getRequestHeader(event, 'host')
    if (!origin || !host || getRequestHeader(event, 'sec-fetch-site') === 'cross-site') throw createError({ statusCode: 403 })
    let originHost = ''
    try { originHost = new URL(origin).host } catch {}
    if (originHost !== host) throw createError({ statusCode: 403 })
    if (!getRequestHeader(event, 'content-type')?.toLowerCase().startsWith('application/json')) throw createError({ statusCode: 415 })
    const length = Number(getRequestHeader(event, 'content-length'))
    if (!Number.isFinite(length) || length < 1 || length > 2048) throw createError({ statusCode: 413 })
    const raw = await readRawBody(event)
    if (!raw || Buffer.byteLength(raw) > 2048) throw createError({ statusCode: 413 })
    let parsed: { question?: unknown }
    try { parsed = JSON.parse(raw) } catch { throw createError({ statusCode: 400 }) }
    if (!validQuestion(parsed?.question)) throw createError({ statusCode: 422 })
    body = JSON.stringify({ question: parsed.question.trim() })
  }
  const base = String(useRuntimeConfig(event).authApiBase).replace(/\/+$/, '')
  let target: URL
  try { target = new URL(base); if (target.protocol !== 'https:' && !(target.protocol === 'http:' && (['localhost','127.0.0.1'].includes(target.hostname) || target.origin === 'http://backend:8000'))) throw new Error() } catch { throw createError({ statusCode: 500, statusMessage: 'Invalid backend configuration' }) }
  let response: Response
  try {
    response = await fetch(base + path, { method, headers: body ? { Accept: 'application/json', 'Content-Type': 'application/json' } : { Accept: 'application/json' }, body, redirect: 'error', signal: AbortSignal.timeout(12000) })
  } catch { throw createError({ statusCode: 502, statusMessage: 'Backend unavailable' }) }
  if (!response.ok) throw createError({ statusCode: [400,404,422,429].includes(response.status) ? response.status : 502, statusMessage: 'Backend request failed' })
  if (!response.headers.get('content-type')?.includes('application/json') || !response.body) throw createError({ statusCode: 502 })
  const reader = response.body.getReader(); const chunks: Uint8Array[] = []; let size = 0
  try {
    while (true) { const { done, value } = await reader.read(); if (done) break; size += value.byteLength; if (size > 2_000_000) throw createError({ statusCode: 502 }); chunks.push(value) }
  } finally { await reader.cancel().catch(() => {}) }
  let data: any
  try { data = JSON.parse(Buffer.concat(chunks).toString('utf8')) } catch { throw createError({ statusCode: 502 }) }
  if (data?.success !== true || !Object.hasOwn(data, 'data')) throw createError({ statusCode: 502 })
  return data
})
