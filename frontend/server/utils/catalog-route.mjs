const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/
const SORTS = ['default', 'newest', 'oldest', 'title_asc', 'title_desc']
const COURSE_LEVELS = ['beginner', 'intermediate', 'advanced']
const COURSE_MODES = ['online', 'in_person']
export function catalogRoute(resource, method, query = {}) {
  const [kind, item, extra] = String(resource).split('/')
  if (extra !== undefined) return null
  if (kind === 'chat' && item === undefined) return method === 'POST' ? '/api/v1/chatbot/ask' : null
  if (method !== 'GET' || !['courses', 'articles'].includes(kind)) return null
  const base = kind === 'courses' ? '/api/v2/courses' : '/api/v1/articles'
  if (item !== undefined && item !== 'filters' && (!SLUG.test(item) || item.length > 140)) return null
  const params = new URLSearchParams()
  if (kind === 'articles') params.set('locale', 'fa')
  if (item === undefined) {
    const page = String(query.page ?? '1')
    const perPage = String(query.per_page ?? '12')
    if (!/^[1-9]\d{0,3}$/.test(page) || !/^[1-9]\d{0,2}$/.test(perPage) || Number(perPage) > 100) return null
    params.set('page', page); params.set('per_page', perPage)
    const textFilters = ['category', 'search', ...(kind === 'courses' ? ['city'] : ['tag'])]
    for (const k of textFilters) {
      const val = query[k]
      if (val === undefined || val === '') continue
      if (typeof val !== 'string' || val.length > 100) return null
      if (k === 'category' && val === 'all') continue
      params.set(k,val)
    }
    const enumFilters = kind === 'courses'
      ? { sort: SORTS, level: COURSE_LEVELS, mode: COURSE_MODES }
      : { sort: SORTS, featured: ['true', 'false'] }
    for (const [k, allowed] of Object.entries(enumFilters)) {
      const val = query[k]
      if (val === undefined || val === '') continue
      if (typeof val !== 'string' || !allowed.includes(val)) return null
      params.set(k, val)
    }
  }
  const suffix = params.toString()
  return base + (item ? '/' + item : '') + (suffix ? '?' + suffix : '')
}
export function validQuestion(value) {
  return typeof value === 'string' && value.trim().length >= 3 && value.length <= 300
}
