<script setup lang="ts">
/**
 * Generic, reusable responsive card grid.
 *
 * Lays out any number of card components on a fully responsive grid
 * (1 → 2 → 3 → 4 columns). Cards are rendered through the default
 * scoped slot; the grid itself is content-agnostic.
 *
 * A `loading` count renders placeholder skeleton cards through the
 * `skeleton` slot (or n × `UiCard :loading` by default), so callers
 * don't have to hand-roll loading layouts.
 *
 * Usage:
 *   <UiCardGrid :items="courses" :loading="pending" skeleton-count="8">
 *     <template #default="{ item }">
 *       <CourseCard :course="item" />
 *     </template>
 *   </UiCardGrid>
 */

interface Props {
  /** Items to render (pass an empty array while loading). */
  items?: unknown[]
  /** Show skeletons instead of items while loading. */
  loading?: boolean
  /** How many skeletons to render while `loading`. */
  skeletonCount?: number
  /** Grid gap variant. */
  gap?: 'sm' | 'md' | 'lg'
}

const props = withDefaults(defineProps<Props>(), {
  items: () => [],
  loading: false,
  skeletonCount: 8,
  gap: 'md',
})

const gapClass = computed(
  () => ({ sm: 'gap-3 sm:gap-4', md: 'gap-4 sm:gap-5', lg: 'gap-6 sm:gap-8' })[props.gap],
)

const gridClass = computed(() => [
  'grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4',
  gapClass.value,
])
</script>

<template>
  <div :class="gridClass" role="list" :aria-busy="loading ? 'true' : undefined">
    <template v-if="loading">
      <div
        v-for="i in skeletonCount"
        :key="`skeleton-${i}`"
        role="listitem"
      >
        <slot name="skeleton" :index="i">
          <UiCard loading />
        </slot>
      </div>
    </template>

    <template v-else>
      <div
        v-for="(item, i) in items"
        :key="i"
        role="listitem"
      >
        <slot :item="item" :index="i" />
      </div>
    </template>
  </div>
</template>
