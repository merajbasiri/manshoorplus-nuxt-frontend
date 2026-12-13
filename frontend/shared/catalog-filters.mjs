// Pure helpers: UI state is separate from the query sent to Nitro.
export function createCatalogFilters() {
  return { category: 'all', search: '', level: 'all', mode: 'all', city: 'all', sort: 'default', tag: 'all', featured: 'all' }
}

export const sortOptions = [
  { label: 'پیش‌فرض', value: 'default' },
  { label: 'جدیدترین', value: 'newest' },
  { label: 'قدیمی‌ترین', value: 'oldest' },
  { label: 'عنوان: الف تا ی', value: 'title_asc' },
  { label: 'عنوان: ی تا الف', value: 'title_desc' },
]
export const featuredOptions = [
  { label: 'همه مقالات', value: 'all' },
  { label: 'ویژه', value: 'true' },
  { label: 'غیر ویژه', value: 'false' },
]

export function filterOptions(items, allLabel) {
  const options = [{ label: allLabel, value: 'all' }]
  const seen = new Set(['all'])
  if (!Array.isArray(items)) return options
  for (const item of items) {
    const value = item?.value ?? item?.name
    const label = item?.label ?? item?.name ?? value
    if (typeof value !== 'string' || !value.trim() || value.length > 100 || seen.has(value) || typeof label !== 'string' || !label.trim()) continue
    seen.add(value)
    options.push({ label, value })
  }
  return options
}

export function buildCatalogQuery(kind, filters, page = 1, perPage = 12) {
  const query = { category: filters.category, search: filters.search.trim(), page, per_page: perPage }
  const keys = kind === 'course' ? ['level', 'mode', 'city', 'sort'] : ['tag', 'featured', 'sort']
  for (const key of keys) {
    const value = filters[key]
    if (value && value !== 'all' && !(key === 'sort' && value === 'default')) query[key] = value
  }
  return query
}

// One replacement updates the applied filters and resets pagination atomically.
export function applyCatalogFilters(filters) {
  return { filters: { ...filters }, page: 1 }
}
