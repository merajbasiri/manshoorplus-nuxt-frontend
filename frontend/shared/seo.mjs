import { safeImage } from './catalog-image.mjs'

export const SITE = 'https://manshoorplus.com'
export const BRAND = 'منشور پلاس'
export const EXCLUDED_PATHS = Object.freeze([
  '/courses/staging-api-test-only',
  '/courses/scratch-creative-programming-demo',
  '/courses/python-foundations-demo',
  '/courses/ai-prompt-engineering-demo',
  '/blog/ai-beginners-guide-demo',
  '/blog/python-for-beginners-demo',
])
const PUBLIC_PAGES = new Set(['/', '/about', '/contactUs', '/courses', '/blog'])
export function validDetailSlug(value, kind) {
  return typeof value === 'string' && value.length <= 140 && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value) && value !== 'filters' && !(kind === 'course' && value === 'catalog')
}
export function normalizePath(path) {
  return typeof path === 'string' ? path.replace(/\/+$/, '') || '/' : ''
}
export function publicPath(path) {
  const clean = normalizePath(path)
  if (EXCLUDED_PATHS.includes(clean)) return false
  if (PUBLIC_PAGES.has(clean)) return true
  const match = /^\/(courses|blog)\/([^/]+)$/.exec(clean)
  return !!match && validDetailSlug(match[2], match[1] === 'courses' ? 'course' : 'article')
}
export function cleanText(value) {
  return typeof value === 'string' ? value.replace(/\s+/gu, ' ').trim() : ''
}
export function descriptionText(...values) {
  const value = values.map(cleanText).find(Boolean) || ''
  const chars = Array.from(value)
  return chars.length <= 160 ? value : chars.slice(0, 159).join('').trimEnd() + '…'
}
export function absoluteImage(value) {
  const safe = safeImage(value)
  return safe ? new URL(safe, SITE).href : undefined
}
export function seoMetadata(input) {
  const path = normalizePath(input.path)
  const indexable = publicPath(path)
  const title = cleanText(input.title) || BRAND
  return {
    title,
    description: descriptionText(input.description),
    canonical: indexable ? SITE + path : undefined,
    robots: indexable ? undefined : 'noindex, nofollow',
    image: absoluteImage(input.image),
    ogTitle: title === BRAND ? title : title + ' | ' + BRAND,
    ogType: input.kind === 'article' ? 'article' : 'website',
  }
}
// A successful HTTP response is not proof of a valid detail record.
export function validDetailRecord(value, slug) {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
    && typeof value.id === 'string' && value.id.trim().length > 0
    && typeof value.title === 'string' && value.title.trim().length > 0
    && value.slug === slug
}
export function detailErrorStatus(status) {
  if (status === 404 || status === 400) return 404
  if (status === 429) return 429
  return 503
}
export function structuredData(input) {
  if (!publicPath(input.path)) return undefined
  const url = SITE + normalizePath(input.path)
  if (input.path === '/') return { '@context': 'https://schema.org', '@type': 'WebSite', name: BRAND, url, inLanguage: 'fa' }
  const description = cleanText(input.contentDescription)
  const name = cleanText(input.contentTitle)
  if (!description || !name) return undefined
  const image = absoluteImage(input.image)
  if (input.kind === 'course') return {
    '@context': 'https://schema.org', '@type': 'Course', name, description, url,
    provider: { '@type': 'Organization', name: BRAND, url: SITE },
    ...(image ? { image } : {}),
  }
  if (input.kind === 'article') return {
    '@context': 'https://schema.org', '@type': 'Article', headline: name, description, url,
    mainEntityOfPage: url, inLanguage: 'fa',
    publisher: { '@type': 'Organization', name: BRAND, url: SITE },
    ...(image ? { image } : {}),
    ...(input.publishedAt ? { datePublished: input.publishedAt } : {}),
  }
  return undefined
}
export function serializeJsonLd(value) {
  return JSON.stringify(value).replace(/</g, '\\u003c').replace(/>/g, '\\u003e').replace(/&/g, '\\u0026')
}
