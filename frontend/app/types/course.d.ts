/**
 * Shared course domain types.
 *
 * Used by the course grid card (`app/components/course/CourseCard.vue`)
 * and any future course listing pages / API responses.
 */

export interface Course {
  /**
   * Stable identifier for v-for keys and router links.
   */
  id: string | number

  /**
   * Course title (Persian / RTL).
   */
  title: string

  /**
   * Short one-line description shown on the card.
   */
  description?: string

  /**
   * Instructor / teacher name shown on the card under the title.
   */
  instructor?: string

  /**
   * Thumbnail image URL.
   */
  image?: string

  /**
   * Image alt text (accessibility).
   */
  imageAlt?: string

  /**
   * Category / topic badge label (e.g. "هوش مصنوعی").
   */
  category?: string

  /**
   * Price in Toman. `null` means not announced; zero means free.
   */
  price?: number | null

  /**
   * Internal route the card links to (e.g. `/courses/123`).
   */
  to?: string
}

/**
 * Props for `CourseCard` / `UAdminCourseGrid`.
 */
export interface CourseCardProps {
  course?: Course

  /**
   * When `true`, renders the card's skeleton loading state.
   */
  loading?: boolean
}
