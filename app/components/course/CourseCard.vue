<script setup lang="ts">
import type { Course } from '~/types/course'

/**
 * Domain-specific course card, wrapping the generic `UiCard`.
 * Owns course-specific formatting (price localization, CTA label)
 * while layout, skeleton state and responsiveness live in `UiCard`.
 */

const props = defineProps<{
  course?: Course
  /** Render the card's skeleton loading state. */
  loading?: boolean
}>()

const priceLabel = computed(() => {
  const price = props.course?.price
  if (price === null || price === undefined) return 'شهریه اعلام نشده'
  if (price === 0) return 'رایگان'
  return `${new Intl.NumberFormat('fa-IR').format(price)} تومان`
})

const isFree = computed(
  () => props.course?.price === 0,
)
</script>

<template>
  <UiCard
    :image="course?.image"
    :image-alt="course?.imageAlt"
    :badge="course?.category"
    :title="course?.title"
    :instructor="course?.instructor"
    :description="course?.description"
    :to="course?.to"
    :loading="loading"
  >
    <template #meta>
      <span
        class="text-sm font-bold whitespace-nowrap"
        :class="isFree ? 'text-success' : 'text-primary'"
      >
        {{ priceLabel }}
      </span>
    </template>

    <template #cta>
      <UButton
        label="مشاهده دوره"
        size="sm"
        variant="soft"
        trailing-icon="i-lucide-arrow-left"
        class="relative z-20"
        :to="course?.to"
      />
    </template>
  </UiCard>
</template>
