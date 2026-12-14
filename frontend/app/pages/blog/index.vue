<script setup lang="ts">
import type { ArticleItem, FiltersResponse, ListResponse } from '~/composables/useCatalog'
import { catalogImage } from '~/composables/useCatalog'
import UIBlogCard from '~/components/ui/UIBlogCard.vue'
import { createCatalogFilters, filterOptions, buildCatalogQuery, applyCatalogFilters, sortOptions, featuredOptions } from '~~/shared/catalog-filters.mjs'
usePublicSeo(() => ({ path: '/blog', title: 'وبلاگ آموزش هوش مصنوعی و برنامه‌نویسی', description: 'وبلاگ منشور پلاس برای مطالعه مطالب آموزشی هوش مصنوعی، برنامه‌نویسی و مسیرهای یادگیری فناوری.' }))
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
const query = computed(() => buildCatalogQuery('article', applied.value.filters, page.value))
const { data: filters, error: filterError, refresh: retryFilters } = await useFetch<FiltersResponse>('/api/catalog/articles/filters')
const { data: posts, status, error, refresh } = await useFetch<ListResponse<ArticleItem>>('/api/catalog/articles', { query })
const categories = computed(() => filterOptions(filters.value?.data.categories, 'تمامی مقالات'))
const tags = computed(() => filterOptions(filters.value?.data.tags, 'تمامی تگ‌ها'))
</script>
<template>
  <div><BlogHero />
    <UContainer class="py-10 space-y-6" dir="rtl">
      <form aria-label="فیلترهای مقالات" class="rounded-2xl border border-default bg-default p-4 sm:p-6" @submit.prevent="applyFilters">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div class="min-w-0">
            <p class="mb-2 text-sm font-medium">جست‌وجو</p>
            <UInput v-model="draft.search" icon="i-lucide-search" maxlength="100" placeholder="عنوان یا موضوع مقاله" aria-label="جست‌وجوی مقالات" class="w-full" />
          </div>
          <div class="min-w-0">
            <p class="mb-2 text-sm font-medium">دسته‌بندی</p>
            <USelect v-model="draft.category" :items="categories" :disabled="categories.length <= 1" aria-label="دسته‌بندی مقاله" class="w-full" />
          </div>
          <div class="min-w-0">
            <p class="mb-2 text-sm font-medium">تگ</p>
            <USelect v-model="draft.tag" :items="tags" :disabled="tags.length <= 1" aria-label="تگ مقالات" class="w-full" />
          </div>
          <div class="min-w-0">
            <p class="mb-2 text-sm font-medium">نوع مقاله</p>
            <USelect v-model="draft.featured" :items="featuredOptions" aria-label="مقالات ویژه" class="w-full" />
          </div>
          <div class="min-w-0">
            <p class="mb-2 text-sm font-medium">مرتب‌سازی</p>
            <USelect v-model="draft.sort" :items="sortOptions" aria-label="مرتب‌سازی مقالات" class="w-full" />
          </div>
        </div>
        <div class="mt-5 flex flex-wrap items-center gap-3">
          <UButton type="submit" icon="i-lucide-filter" :loading="status === 'pending'">اعمال فیلترها</UButton>
          <UButton type="button" color="neutral" variant="outline" @click="resetFilters">پاک کردن فیلترها</UButton>
        </div>
      </form>
      <p v-if="filterError" role="alert">دریافت گزینه‌های فیلتر ناموفق بود. <UButton variant="ghost" @click="retryFilters()">تلاش دوباره</UButton></p>
      <p v-if="status === 'success' && !error && posts" role="status" class="text-sm text-muted">{{ posts.meta.total.toLocaleString('fa-IR') }} مقاله پیدا شد.</p>
      <div v-if="error" role="alert">دریافت مقالات ناموفق بود. <UButton @click="refresh()">تلاش دوباره</UButton></div>
      <div v-else-if="status === 'pending'" role="status" aria-label="در حال دریافت مقالات" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"><UIBlogCard v-for="n in 3" :key="n" is-loading /></div>
      <div v-else-if="posts?.data.length" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"><UIBlogCard v-for="post in posts.data" :key="post.id" :title="post.title" :description="post.excerpt" :image="catalogImage(post.image_url || post.cover_image)" :date="post.published_at || undefined" :badge="post.category?.name" :to="'/blog/' + encodeURIComponent(post.slug)" /></div>
      <div v-else class="text-center text-muted">
        <p>مقاله‌ای با این فیلترها پیدا نشد.</p>
        <UButton class="mt-3" variant="ghost" @click="resetFilters">نمایش همه مقالات</UButton>
      </div>
      <div v-if="page > 1 || (posts?.meta.total_pages || 0) > 1" class="flex flex-wrap items-center justify-center gap-3"><UButton :disabled="page <= 1 || status === 'pending'" @click="changePage(-1)">قبلی</UButton><span>{{ page.toLocaleString('fa-IR') }} / {{ (posts?.meta.total_pages || 1).toLocaleString('fa-IR') }}</span><UButton :disabled="status === 'pending' || page >= (posts?.meta.total_pages || 1)" @click="changePage(1)">بعدی</UButton></div>
    </UContainer>
  </div>
</template>
