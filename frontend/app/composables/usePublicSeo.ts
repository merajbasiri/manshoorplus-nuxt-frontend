import { BRAND, seoMetadata, structuredData, serializeJsonLd, type SeoInput } from '~~/shared/seo.mjs'

/** Public metadata only. The edge still controls HTTP robots headers per host. */
export function usePublicSeo(input: () => SeoInput) {
  const meta = computed(() => seoMetadata(input()))
  const schema = computed(() => structuredData(input()))

  useSeoMeta({
    title: () => meta.value.title,
    description: () => meta.value.description,
    robots: () => meta.value.robots,
    ogTitle: () => meta.value.ogTitle,
    ogDescription: () => meta.value.description,
    ogUrl: () => meta.value.canonical,
    ogImage: () => meta.value.image,
    ogType: () => meta.value.ogType,
    ogSiteName: BRAND,
    ogLocale: 'fa_IR',
    twitterCard: () => meta.value.image ? 'summary_large_image' : 'summary',
    twitterTitle: () => meta.value.ogTitle,
    twitterDescription: () => meta.value.description,
    twitterImage: () => meta.value.image,
  })
  useHead(() => ({
    link: meta.value.canonical ? [{ rel: 'canonical', href: meta.value.canonical }] : [],
    script: schema.value ? [{
      key: 'mp-jsonld',
      type: 'application/ld+json',
      innerHTML: serializeJsonLd(schema.value),
    }] : [],
  }))
}
