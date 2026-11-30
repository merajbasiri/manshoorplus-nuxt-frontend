<script setup lang="ts">
/**
 * UIBlogCard — generic blog/article card.
 *
 * A thin wrapper around Nuxt UI's `UBlogPost` so every article card on the
 * site shares one look. All skin deltas (radius, shadow, hover lift, type
 * scale, clamping) live in `app/app.config.ts` (`ui.blogPost`) and are drawn
 * from the `--app-*` design tokens — nothing is hard-coded here.
 *
 * Media is a fixed 16:9 box with three states:
 *  - `isLoading`  → skeleton placeholder (16:9 + copy lines)
 *  - `image`      → cover image (falls back on a broken URL)
 *  - no image     → static icon placeholder
 *
 * The card fills its grid cell (`h-full`) and uses logical utilities only,
 * so it works in RTL and in both colour modes.
 */

interface BlogAuthor {
  name?: string
  description?: string
  avatar?: { src?: string, alt?: string }
  to?: string
}

interface Props {
  /** Post title (clamped to two lines by the theme). */
  title?: string
  /** Short excerpt (clamped to two lines). */
  description?: string
  /** Cover image URL. */
  image?: string
  /** Cover alt text; falls back to `title`. */
  imageAlt?: string
  /** Publication date — formatted by `UBlogPost`. */
  date?: string | Date
  /** Category chip label on the meta row. */
  badge?: string
  /** Author(s) rendered under the excerpt. */
  authors?: BlogAuthor[]
  /** Route the whole card links to. */
  to?: string
  /** `vertical` (image above) or `horizontal` (image beside text on `lg`). */
  orientation?: 'vertical' | 'horizontal'
  /** Nuxt UI surface variant. */
  variant?: 'outline' | 'soft' | 'subtle' | 'ghost' | 'naked'
  /** When `true`, renders a skeleton placeholder instead of the content. */
  isLoading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  orientation: 'vertical',
  variant: 'subtle',
  isLoading: false,
})

/** A new URL deserves another attempt, so the fallback resets per image. */
const imageFailed = ref(false)
watch(() => props.image, () => {
  imageFailed.value = false
})
</script>

<template>
  <UBlogPost
    :as="isLoading ? 'div' : 'article'"
    :variant="variant"
    :orientation="orientation"
    :to="isLoading ? undefined : to"
    :title="isLoading ? undefined : title"
    :description="isLoading ? undefined : description"
    :date="isLoading ? undefined : date"
    :badge="isLoading ? undefined : badge"
    :authors="isLoading ? undefined : authors"
    :aria-busy="isLoading || undefined"
  >
    <!-- 16:9 media: skeleton → image → static placeholder -->
    <template #header>
      <USkeleton
        v-if="isLoading"
        class="size-full rounded-none bg-accented"
      />

      <img
        v-else-if="image && !imageFailed"
        :src="image"
        :alt="imageAlt ?? title ?? ''"
        loading="lazy"
        decoding="async"
        class="size-full object-cover object-center transition-transform duration-(--app-duration-slow) ease-(--app-ease-in-out-smooth) group-hover/blog-post:scale-[1.04] motion-reduce:transform-none motion-reduce:transition-none"
        @error="imageFailed = true"
      >

      <div
        v-else
        aria-hidden="true"
        class="flex size-full items-center justify-center bg-accented"
      >
        <UIcon name="i-lucide-image" class="size-7 text-dimmed" />
      </div>
    </template>

    <!-- Skeleton copy (only replaces the body while loading) -->
    <template v-if="isLoading" #body>
      <div class="flex flex-col gap-2.5">
        <USkeleton class="h-4 w-24 rounded-full bg-accented" />
        <div class="mt-1 flex flex-col gap-1.5">
          <USkeleton class="h-4 w-11/12 bg-accented" />
          <USkeleton class="h-4 w-3/4 bg-accented" />
        </div>
        <div class="mt-1 flex flex-col gap-1.5">
          <USkeleton class="h-3 w-full bg-accented" />
          <USkeleton class="h-3 w-2/3 bg-accented" />
        </div>
        <USkeleton class="mt-2 h-8 w-28 rounded-full bg-accented" />
      </div>
    </template>
  </UBlogPost>
</template>
