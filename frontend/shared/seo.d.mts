export const SITE: string
export const BRAND: string
export const EXCLUDED_PATHS: readonly string[]
export interface SeoInput {
  path: string
  title: string
  description: string
  image?: string | null
  kind?: 'course' | 'article'
  contentTitle?: string
  contentDescription?: string
  publishedAt?: string | null
}
export function validDetailSlug(value: unknown, kind?: 'course' | 'article'): value is string
export function validDetailRecord(value: unknown, slug: string): boolean
export function normalizePath(path: unknown): string
export function publicPath(path: unknown): boolean
export function cleanText(value: unknown): string
export function descriptionText(...values: unknown[]): string
export function absoluteImage(value: unknown): string | undefined
export function seoMetadata(input: SeoInput): {
  title: string
  description: string
  canonical?: string
  robots?: string
  image?: string
  ogTitle: string
  ogType: 'article' | 'website'
}
export function detailErrorStatus(status: unknown): number
export function structuredData(input: SeoInput): Record<string, unknown> | undefined
export function serializeJsonLd(value: Record<string, unknown>): string
