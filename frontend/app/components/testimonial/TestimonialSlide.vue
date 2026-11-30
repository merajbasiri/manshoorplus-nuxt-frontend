<script setup lang="ts">
import type { Testimonial } from '~/types/testimonial'

/**
 * A single student testimonial slide.
 *
 * Renders one centred quote on the section band — no card chrome — matching
 * the section design: quote text framed by two decorative quote marks,
 * followed by the student's avatar, name and role.
 *
 * RTL-first: uses logical utilities (`start-*`, `end-*`, `text-start`) and
 * inherits the document direction.
 */

const props = defineProps<{
  /** Testimonial to render. */
  testimonial?: Testimonial
}>()

/**
 * آواتار فعلاً با `src=\"#\"` (جای‌گذار) تنظیم شده است. چون مرورگر این مسیر را
 * پیش از hydration بارگذاری و رد می‌کند، رویداد خطای `UAvatar` ممکن است از دست
 * برود؛ پس پس از mount وضعیت تصویر را بررسی می‌کنیم تا به‌جای آیکون شکسته،
 * حروف اول نام روی آواتار نمایش داده شود.
 */
const avatarRef = ref<HTMLElement | null>(null)
const avatarFailed = ref(false)

onMounted(() => {
  const img = avatarRef.value?.querySelector('img')
  if (img && img.complete && img.naturalWidth === 0) {
    avatarFailed.value = true
  }
})
</script>

<template>
  <figure class="flex flex-col items-center text-center">
    <!-- نقل قول با دو علامت نقل‌قول تزئینی در ابتدا و انتها -->
    <div class="relative mx-auto max-w-3xl px-9 sm:px-14">
      <UIcon
        name="i-lucide-quote"
        class="absolute start-0 top-0 size-7 text-primary/30 sm:size-9"
        aria-hidden="true"
      />

      <blockquote
        class=" leading-9 text-toned  sm:leading-10 text-lg lg:leading-[3rem]"
      >
        {{ testimonial?.quote }}
      </blockquote>

      <UIcon
        name="i-lucide-quote"
        class="absolute bottom-0 end-0 size-7 rotate-180 text-primary/30 sm:size-9"
        aria-hidden="true"
      />
    </div>

    <!-- معرف دانشجو: آواتار + نام و رشته -->
    <figcaption class="mt-7 flex items-center gap-3">
      <span ref="avatarRef" class="shrink-0">
        <UAvatar
          :src="avatarFailed ? undefined : (testimonial?.avatar ?? '#')"
          :alt="testimonial?.name"
          size="lg"
          :ui="{ root: 'ring-2 ring-primary/20', fallback: 'font-bold' }"
        />
      </span>

      <span class="text-start">
        <span class="block font-bold text-highlighted">
          {{ testimonial?.name }}
        </span>
        <span
          v-if="testimonial?.role"
          class="mt-0.5 block text-sm text-muted"
        >
          {{ testimonial?.role }}
        </span>
      </span>
    </figcaption>
  </figure>
</template>
