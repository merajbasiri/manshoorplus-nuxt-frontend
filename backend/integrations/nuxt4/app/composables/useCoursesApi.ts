/** Typed client for the article-style public course catalogue. */
export type CourseLevel = 'beginner' | 'intermediate' | 'advanced'
export type CourseMode = 'online' | 'in_person'
export type CourseSort = 'default' | 'newest' | 'oldest' | 'title_asc' | 'title_desc'

export type CourseSession = {
  id: string
  course_id: string
  mode: CourseMode
  city: string | null
  venue: string | null
  start_date: string
  schedule: string
  price: number
  capacity: number
  remaining_capacity: number
  registration_open: boolean
  is_active: boolean
}

export type CourseCategory = { id: null; name: string; slug: string }
export type CourseCategoryFilter = CourseCategory & { value: string; label: string }

export type CourseSummary = {
  id: string
  title: string
  slug: string
  excerpt: string
  image: string | null
  image_url: string | null
  category: CourseCategory | null
  status: 'active'
  level: CourseLevel
  duration_hours: number | null
  registration_open: boolean
  available_modes: CourseMode[]
  next_start_date: string | null
  starting_price: number | null
  instructors: string[]
  created_at: string | null
}

export type CourseDetail = CourseSummary & {
  description: string
  syllabus: string[]
  prerequisites: string[]
  sessions: CourseSession[]
  related_courses: CourseSummary[]
}

export type CourseListResponse = {
  success: true
  message: string
  data: CourseSummary[]
  meta: {
    current_page: number
    per_page: number
    total: number
    total_pages: number
    has_next: boolean
    has_prev: boolean
  }
  links: {
    self: string
    first: string
    prev: string | null
    next: string | null
    last: string
  }
}

export type CourseDetailResponse = {
  success: true
  message: string
  data: CourseDetail
}

export type CourseFiltersResponse = {
  success: true
  message: string
  data: {
    all: { value: "all"; label: string }
    categories: CourseCategoryFilter[]
    levels: Array<{ value: CourseLevel; label: string }>
    modes: Array<{ value: CourseMode; label: string }>
    cities: Array<{ value: string; label: string }>
    sort_options: Array<{ value: CourseSort; label: string }>
  }
}

export type CourseListQuery = {
  page?: number
  per_page?: number
  search?: string
  q?: string
  level?: CourseLevel
  category?: string
  mode?: CourseMode
  city?: string
  sort?: CourseSort
}

export function useCoursesApi() {
  const list = (query: CourseListQuery = {}) =>
    $fetch<CourseListResponse>('/api/mp/v2/courses', { query })

  const catalog = () =>
    $fetch<{
      success: true
      message: string
      data: {
        all: { value: 'all'; label: string }
        categories: CourseCategoryFilter[]
        courses: CourseSummary[]
      }
      meta: { total: number; truncated: boolean }
    }>('/api/mp/v2/courses/catalog')

  const filters = () =>
    $fetch<CourseFiltersResponse>('/api/mp/v2/courses/filters')

  const detail = (slug: string) => {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
      throw new Error('شناسه دوره معتبر نیست')
    }
    return $fetch<CourseDetailResponse>(`/api/mp/v2/courses/${encodeURIComponent(slug)}`)
  }

  const sessions = (slug: string, query: { mode?: CourseMode; city?: string } = {}) => {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug)) {
      throw new Error('شناسه دوره معتبر نیست')
    }
    return $fetch<{
      success: true
      message: string
      data: CourseSession[]
      meta: { total: number }
    }>(`/api/mp/v2/courses/${encodeURIComponent(slug)}/sessions`, { query })
  }

  return { list, catalog, filters, detail, sessions }
}
