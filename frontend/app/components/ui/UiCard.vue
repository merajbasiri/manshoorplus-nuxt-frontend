<script setup lang="ts">
/**
 * Generic, reusable card for Nuxt UI based grids.
 *
 * Renders a `UCard`-based container with:
 *  - an optional image (16:9) with a trailing badge
 *  - a title block, an optional instructor line and a description
 *  - equal-height cards inside a grid (`h-full` + a growing body)
 *  - a footer slot containing meta + CTA
 *  - a full skeleton loading state (via `loading`)
 *
 * Fully responsive (aspect-ratio thumbnail, fluid text sizes).
 * RTL-friendly (uses logical `end-*` / `ms-*` utilities).
 *
 * Domain-generic: callers pass their own strings/links, so this can be
 * reused for courses, articles, products, etc. See
 * `app/components/course/CourseCard.vue` for a domain-specific wrapper.
 */

interface Props {
  /** Card thumbnail URL. */
  image?: string
  /** Thumbnail alt text; falls back to `title`. */
  imageAlt?: string
  /** Badge label overlayed on the thumbnail (top/end). */
  badge?: string
  /** Card title (shown as h3, clamped to 2 lines). */
  title?: string
  /**
   * Optional instructor / author name, shown under the title with a user icon.
   * Domain-agnostic: any single-line attribution works (teacher, author, …).
   */
  instructor?: string
  /** Card description (clamped to 2 lines). */
  description?: string
  /** Nuxt route the whole card links to (e.g. `/courses/1`). */
  to?: string
  /** Tailwind text/color classes for the price / meta line. */
  metaClass?: string
  /** When `true`, renders a skeleton placeholder instead of content. */
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
})

// نکته: کلیدهای تم `UCard` در Nuxt UI v4 عبارتند از `root` / `header` / `body` /
// `footer` (در نسخهٔ ۳ `base` بود) و محتوای اصلی از طریق اسلات پیش‌فرض
// (نه `#body`) وارد می‌شود.
const imageFailed = ref(false)
watch(() => props.image, () => { imageFailed.value = false })
const cardUi = {
  root: 'group relative flex h-full flex-col overflow-hidden bg-elevated/75 hover:bg-accented/35 rounded-2xl shadow-[var(--app-shadow-card)] transition duration-[var(--app-duration-base)] ease-[var(--app-ease-out-soft)] hover:shadow-[var(--app-shadow-lg)] hover:-translate-y-1',
  header: 'p-0 sm:p-0 rounded-md overflow-hidden',
  body: 'flex-1 p-4 sm:p-5 pt-4',
  footer: 'border-t border-default p-4 sm:p-5 pt-2',
}
</script>

<template>
  <UCard
    variant="subtle"
    :ui="cardUi"
    :as="loading ? 'div' : 'article'"
    :aria-busy="loading ? 'true' : undefined"
  >
    <!-- Thumbnail + badge -->
    <template #header>
      <div
        class="relative aspect-[16/9] w-full overflow-hidden rounded-t-[inherit] bg-muted"
      >
        <USkeleton
          v-if="loading"
          class="absolute inset-0 rounded-none"
        />

        <template v-else>
          <img
            v-if="image && !imageFailed"
            @error="imageFailed = true"
            :src="image"
            :alt="imageAlt ?? title"
            class="h-full w-full object-cover transition duration-[var(--app-duration-slow)] ease-[var(--app-ease-in-out-smooth)] group-hover:scale-[1.04]"
            loading="lazy"
          />

          <div v-else class="flex h-full w-full items-center justify-center text-muted" aria-hidden="true"><UIcon name="i-lucide-image" class="size-8" /></div>

          <UBadge
            v-if="badge"
            :label="badge"
            color="primary"
            variant="solid"
            size="xs"
            class="absolute font-light top-3 end-4 shadow-sm"
          />
        </template>
      </div>
    </template>

    <!-- Card overlay link (whole card clickable) -->
    <NuxtLink
      v-if="!loading && to"
      :to="to"
      class="absolute inset-0 z-10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
      :aria-label="title"
    />

    <!-- Title / instructor / description (default slot) -->
    <div v-if="loading" class="flex flex-col gap-3">
      <USkeleton class="h-3.5 w-2/3" />
      <USkeleton class="h-3 w-2/5" />
      <USkeleton class="h-3 w-1/2" />
    </div>

    <template v-else>
      <h3
        v-if="title"
        class="text-lg font-bold text-highlighted leading-8 line-clamp-2"
      >
        {{ title }}
      </h3>

      <div
        v-if="instructor"
        class="mt-1.5 flex items-center gap-1.5 text-sm text-muted"
      >
        <UIcon
          name="i-lucide-user-round"
          class="size-4 shrink-0 text-primary"
        />
        <span class="truncate">{{ instructor }}</span>
      </div>

      <p
        v-if="description"
        class="mt-1.5 text-sm  text-muted leading-6 sm:leading-7 line-clamp-2"
      >
        {{ description }}
      </p>
    </template>

    <!-- Meta + CTA -->
    <template #footer>
      <div class="flex items-center justify-between gap-3">
        <div v-if="loading" class="flex w-full items-center justify-between">
          <USkeleton class="h-4 w-20" />
          <USkeleton class="h-8 w-20 rounded-md" />
        </div>

        <template v-else>
          <slot name="meta" />

          <slot name="cta" />
        </template>
      </div>
    </template>
  </UCard>
</template>
