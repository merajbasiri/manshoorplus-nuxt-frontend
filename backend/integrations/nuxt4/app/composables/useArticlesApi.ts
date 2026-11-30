/** Strongly typed article API handoff. Additive to existing /api/mp/content routes. */
export type ArticleAuthor = {
  id: string | number | null
  name: string | null
  avatar: string | null
}
export type ArticleTaxonomyItem = {
  id: string | number | null
  name: string
  slug: string
}
export type ArticleSummary = {
  id: string // Existing CMS UUID, NOT a numeric surrogate
  title: string
  slug: string
  excerpt: string
  image: string | null
  image_url: string | null
  cover_image: string | null
  status: 'published'
  reading_time: number | null
  views_count: number | null
  author: ArticleAuthor
  category: ArticleTaxonomyItem | null
  tags: ArticleTaxonomyItem[]
  published_at: string | null
  created_at: string
  updated_at: string
}
export type ArticleDetail = ArticleSummary & {
  body: string
  image_alt: string | null
  seo_title: string | null
  seo_description: string | null
  featured: boolean
  locale: string
  related_articles: ArticleSummary[]
}
export type PageMeta = {
  current_page: number
  per_page: number
  total: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}
export type PageLinks = {
  self: string
  first: string
  prev: string | null
  next: string | null
  last: string
}
export type ArticleListResponse = {
  success: true
  message: string
  data: ArticleSummary[]
  meta: PageMeta
  links: PageLinks
}
export type ArticleDetailResponse = {
  success: true
  message: string
  data: ArticleDetail
}
export type ArticleFilterResponse = {
  success: true
  message: string
  data: { categories: ArticleTaxonomyItem[]; tags: ArticleTaxonomyItem[] }
}
export type ArticleQuery = {
  page?: number
  per_page?: number
  locale?: string
  search?: string
  category?: string
  tag?: string
  featured?: boolean
  sort?: 'default' | 'newest' | 'oldest' | 'title_asc' | 'title_desc'
}

/** Composables must be called from a Nuxt setup context. */
export function useArticleList(filters: ArticleQuery = {}) {
  return useFetch<ArticleListResponse>('/api/mp/articles', { query: filters })
}
export function useArticleDetail(slug: string, locale = 'fa') {
  return useFetch<ArticleDetailResponse>(
    '/api/mp/articles/' + encodeURIComponent(slug),
    { query: { locale } },
  )
}
export function useArticleFilterOptions(locale = 'fa') {
  return useFetch<ArticleFilterResponse>('/api/mp/articles/filters', {
    query: { locale },
  })
}
