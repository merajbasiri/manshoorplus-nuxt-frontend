<script setup lang="ts">
import type { CourseItem, FiltersResponse, ListResponse } from '~/composables/useCatalog'
import { toCatalogCard } from '~/composables/useCatalog'
import { createCatalogFilters, filterOptions, buildCatalogQuery, applyCatalogFilters, sortOptions } from '~~/shared/catalog-filters.mjs'
const props = withDefaults(defineProps<{ full?: boolean }>(), { full: false })
const draft = reactive(createCatalogFilters())
const applied = ref(applyCatalogFilters(draft))
const page = computed(() => applied.value.page)
function applyFilters() { applied.value = applyCatalogFilters(draft) }
function resetFilters() {
  Object.assign(draft, createCatalogFilters())
  applyFilters()
}
function changePage(delta: number) {
  applied.value = { ...applied.value, page: Math.max(1, page.value + delta) }
}
// Keep the compact homepage category filter immediate; full catalog uses explicit apply.
watch(() => draft.category, () => { if (!props.full) applyFilters() })
const query = computed(() => buildCatalogQuery('course', applied.value.filters, page.value, props.full ? 12 : 4))
const { data: filters, error: filterError, refresh: retryFilters } = await useFetch<FiltersResponse>('/api/catalog/courses/filters')
const { data: list, status, error, refresh } = await useFetch<ListResponse<CourseItem>>('/api/catalog/courses', { query })
const categories = computed(() => filterOptions(filters.value?.data.categories, 'تمامی دوره‌ها'))
const levels = computed(() => filterOptions(filters.value?.data.levels, 'تمامی سطح‌ها'))
const modes = computed(() => filterOptions(filters.value?.data.modes, 'تمامی شیوه‌ها'))
const cities = computed(() => filterOptions(filters.value?.data.cities, 'تمامی شهرها'))
const courses = computed(() => (list.value?.data || []).map(toCatalogCard))
</script>
<template>
  <section id="courses" dir="rtl" class="mx-auto gap-6 min-w-0 w-full max-w-9/10 px-4 py-12 sm:px-6 lg:px-8">
    <h2 class="text-center text-2xl font-bold text-default">دوره‌های آموزشی</h2>
    <p class="mx-auto mt-4 max-w-2xl text-center text-muted">دوره‌های منشور پلاس را بر اساس موضوع انتخاب کنید.</p>
    <form v-if="full" aria-label="فیلترهای دوره‌ها" class="mx-auto mt-6 max-w-5xl rounded-2xl border border-default bg-default p-4 sm:p-6" @submit.prevent="applyFilters">
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <div class="min-w-0">
          <p class="mb-2 text-sm font-medium">جست‌وجو</p>
          <UInput v-model="draft.search" icon="i-lucide-search" maxlength="100" placeholder="نام یا موضوع دوره" aria-label="جست‌وجوی دوره" class="w-full" />
        </div>
        <div class="min-w-0">
          <p class="mb-2 text-sm font-medium">دسته‌بندی</p>
          <USelect v-model="draft.category" :items="categories" :disabled="categories.length <= 1" aria-label="دسته‌بندی دوره‌ها" class="w-full" />
        </div>
        <div class="min-w-0">
          <p class="mb-2 text-sm font-medium">سطح آموزشی</p>
          <USelect v-model="draft.level" :items="levels" :disabled="levels.length <= 1" aria-label="سطح دوره" class="w-full" />
        </div>
        <div class="min-w-0">
          <p class="mb-2 text-sm font-medium">نوع برگزاری</p>
          <USelect v-model="draft.mode" :items="modes" :disabled="modes.length <= 1" aria-label="نوع برگزاری دوره" class="w-full" />
        </div>
        <div class="min-w-0">
          <p class="mb-2 text-sm font-medium">شهر</p>
          <USelect v-model="draft.city" :items="cities" :disabled="cities.length <= 1" aria-label="شهر برگزاری دوره" class="w-full" />
        </div>
        <div class="min-w-0">
          <p class="mb-2 text-sm font-medium">مرتب‌سازی</p>
          <USelect v-model="draft.sort" :items="sortOptions" aria-label="مرتب‌سازی دوره‌ها" class="w-full" />
        </div>
      </div>
      <div class="mt-5 flex flex-wrap items-center gap-3">
        <UButton type="submit" icon="i-lucide-filter" :loading="status === 'pending'">اعمال فیلترها</UButton>
        <UButton type="button" color="neutral" variant="outline" @click="resetFilters">پاک کردن فیلترها</UButton>
      </div>
      <p v-if="!filterError && (modes.length <= 1 || cities.length <= 1)" class="mt-3 text-xs text-muted">نوع برگزاری و شهر بر اساس نوبت‌های دارای ظرفیت نمایش داده می‌شوند.</p>
    </form>
    <div v-else class="mx-auto mt-6 flex max-w-3xl flex-wrap items-center justify-center gap-3">
      <USelect v-model="draft.category" :items="categories" :disabled="categories.length <= 1" aria-label="دسته‌بندی دوره‌ها" class="w-full sm:w-auto sm:min-w-52" />
    </div>
    <div v-if="filterError" role="alert" class="mt-3 text-center text-muted">دریافت گزینه‌های فیلتر ناموفق بود. <UButton variant="ghost" @click="retryFilters()">تلاش دوباره</UButton></div>
    <p v-if="full && status === 'success' && !error && list" role="status" class="mt-6 text-sm text-muted">{{ list.meta.total.toLocaleString('fa-IR') }} دوره پیدا شد.</p>
    <div v-if="error" role="alert" class="mt-8 text-center">دریافت دوره‌ها ناموفق بود. <UButton @click="refresh()">تلاش دوباره</UButton></div>
    <div v-else-if="status === 'pending'" role="status" aria-label="در حال دریافت دوره‌ها" class="grid grid-cols-1 gap-2 mt-8 sm:grid-cols-2 xl:grid-cols-4"><CourseCard v-for="n in 4" :key="n" loading /></div>
    <div v-else-if="courses.length" class="grid grid-cols-1 gap-2 mt-8 sm:grid-cols-2 xl:grid-cols-4"><CourseCard v-for="course in courses" :key="course.id" :course="course" /></div>
    <div v-else class="mt-8 text-center text-muted">
      <p>دوره‌ای با این فیلترها پیدا نشد.</p>
      <UButton v-if="full" class="mt-3" variant="ghost" @click="resetFilters">نمایش همه دوره‌ها</UButton>
    </div>
    <div v-if="full && (page > 1 || (list?.meta.total_pages || 0) > 1)" class="mt-8 flex flex-wrap items-center justify-center gap-3">
      <UButton :disabled="page <= 1 || status === 'pending'" @click="changePage(-1)">قبلی</UButton><span>{{ page.toLocaleString('fa-IR') }} / {{ (list?.meta.total_pages || 1).toLocaleString('fa-IR') }}</span><UButton :disabled="status === 'pending' || page >= (list?.meta.total_pages || 1)" @click="changePage(1)">بعدی</UButton>
    </div>
    <div v-if="!full" class="mt-8 text-center"><UButton to="/courses" variant="outline">تمامی دوره‌ها</UButton></div>
  </section>
</template>
