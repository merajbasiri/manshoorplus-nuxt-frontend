<script setup lang="ts">
import type { CourseItem, FiltersResponse, ListResponse } from '~/composables/useCatalog'
import { toCatalogCard } from '~/composables/useCatalog'
const props = withDefaults(defineProps<{ full?: boolean }>(), { full: false })
const category = ref('all')
const page = ref(1)
const search = ref('')
const query = computed(() => ({ category: category.value, page: page.value, per_page: props.full ? 12 : 4, search: search.value.trim() }))
const { data: filters, error: filterError, refresh: retryFilters } = await useFetch<FiltersResponse>('/api/catalog/courses/filters')
const { data: list, status, error, refresh } = await useFetch<ListResponse<CourseItem>>('/api/catalog/courses', { query })
const categories = computed(() => [{ label: 'تمامی دوره‌ها', value: 'all' }, ...(filters.value?.data.categories || []).map(x => ({ label: x.label || x.name, value: x.value || x.name }))])
watch([category, search], () => { page.value = 1 })
const courses = computed(() => (list.value?.data || []).map(toCatalogCard))
</script>
<template>
  <section id="courses" dir="rtl" class="mx-auto gap-6 min-w-0 w-full max-w-9/10 px-4 py-12 sm:px-6 lg:px-8">
    <h2 class="text-center text-2xl font-bold text-default">دوره‌های آموزشی</h2>
    <p class="mx-auto mt-4 max-w-2xl text-center text-muted">دوره‌های منشور پلاس را بر اساس موضوع انتخاب کنید.</p>
    <div class="mx-auto mt-6 flex max-w-3xl flex-wrap items-center justify-center gap-3">
      <USelect v-model="category" :items="categories" aria-label="دسته‌بندی دوره‌ها" class="min-w-52" />
      <UInput v-if="full" v-model="search" maxlength="100" placeholder="جست‌وجوی دوره" aria-label="جست‌وجوی دوره" />
    </div>
    <div v-if="filterError" class="mt-3 text-center text-muted">دریافت دسته‌بندی‌ها ناموفق بود. <UButton variant="ghost" @click="retryFilters()">تلاش دوباره</UButton></div>
    <div v-if="error" role="alert" class="mt-8 text-center">دریافت دوره‌ها ناموفق بود. <UButton @click="refresh()">تلاش دوباره</UButton></div>
    <div v-else-if="status === 'pending'" class="grid grid-cols-1 gap-2 mt-8 sm:grid-cols-2 xl:grid-cols-4"><CourseCard v-for="n in 4" :key="n" loading /></div>
    <div v-else-if="courses.length" class="grid grid-cols-1 gap-2 mt-8 sm:grid-cols-2 xl:grid-cols-4"><CourseCard v-for="course in courses" :key="course.id" :course="course" /></div>
    <p v-else class="mt-8 text-center text-muted">دوره‌ای در این دسته پیدا نشد.</p>
    <div v-if="full && (list?.meta.total_pages || 0) > 1" class="mt-8 flex justify-center gap-3">
      <UButton :disabled="page <= 1" @click="page--">قبلی</UButton><span>{{ page.toLocaleString('fa-IR') }} / {{ list?.meta.total_pages.toLocaleString('fa-IR') }}</span><UButton :disabled="page >= (list?.meta.total_pages || 1)" @click="page++">بعدی</UButton>
    </div>
    <div v-if="!full" class="mt-8 text-center"><UButton to="/courses" variant="outline">تمامی دوره‌ها</UButton></div>
  </section>
</template>
