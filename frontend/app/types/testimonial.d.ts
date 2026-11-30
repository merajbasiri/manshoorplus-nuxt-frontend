/**
 * Shared testimonial domain types.
 *
 * Used by the student testimonials carousel
 * (`app/components/main/Testimonials.vue`) and its slide
 * (`app/components/testimonial/TestimonialSlide.vue`).
 */

export interface Testimonial {
  /** Stable identifier for v-for keys. */
  id: string | number

  /** Student name (Persian / RTL). */
  name: string

  /** Field of study / role shown under the name. */
  role?: string

  /** Avatar image URL. Currently a `#` placeholder until real photos land. */
  avatar?: string

  /** The testimonial body text. */
  quote: string
}
