import type { Course } from '~/types/course'
export type Taxonomy = { id: string | number | null; name: string; slug: string; value?: string; label?: string }
export type CourseSession = { id: string; course_id: string; mode: 'online' | 'in_person'; city: string | null; start_date: string; schedule: string; price: number; remaining_capacity: number; registration_open: boolean; is_active: boolean }
export type CourseItem = { id: string; title: string; slug: string; excerpt: string; image: string | null; image_url: string | null; category: Taxonomy | null; level: string; duration_hours: number | null; starting_price: number | null; instructors: string[]; registration_open: boolean; next_start_date: string | null; available_modes: string[]; description?: string; syllabus?: string[]; prerequisites?: string[]; sessions?: CourseSession[] }
export type ArticleItem = { id: string; title: string; slug: string; excerpt: string; image: string | null; image_url: string | null; cover_image: string | null; category: Taxonomy | null; published_at: string | null; image_alt?: string | null; body?: string; seo_title?: string | null; seo_description?: string | null }
export type ListResponse<T> = { success: true; data: T[]; meta: { total: number; total_pages: number; current_page: number } }
export type DetailResponse<T> = { success: true; data: T }
export type FilterFacet = { value: string; label: string }
export type FiltersResponse = { success: true; data: { categories: Taxonomy[]; levels?: FilterFacet[]; modes?: FilterFacet[]; cities?: FilterFacet[]; sort_options?: FilterFacet[]; tags?: Taxonomy[] } }
import { safeImage as catalogImage } from '~~/shared/catalog-image.mjs'
export { catalogImage }
export function toCatalogCard(course: CourseItem): Course {
  return { id: course.id, title: course.title, description: course.excerpt || undefined,
    image: catalogImage(course.image_url || course.image), imageAlt: course.title,
    instructor: course.instructors?.join('، ') || undefined, category: course.category?.name,
    price: course.starting_price, to: '/courses/' + encodeURIComponent(course.slug) }
}
