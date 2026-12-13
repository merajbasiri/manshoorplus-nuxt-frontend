<script setup lang="ts">
import type { ArticleItem, FiltersResponse, ListResponse } from '~/composables/useCatalog'
import { catalogImage } from '~/composables/useCatalog'
import UIBlogCard from '~/components/ui/UIBlogCard.vue'
usePublicSeo(() => ({ path: '/blog', title: 'وبلاگ آموزش هوش مصنوعی و برنامه‌نویسی', description: 'وبلاگ منشور پلاس برای مطالعه مطالب آموزشی هوش مصنوعی، برنامه‌نویسی و مسیرهای یادگیری فناوری.' }))
const category = ref('all'); const search = ref(''); const page = ref(1)
watch([category, search], () => { page.value = 1 })
const query = computed(() => ({ category: category.value, search: search.value.trim(), page: page.value, per_page: 12 }))
const { data: filters, error: filterError, refresh: retryFilters } = await useFetch<FiltersResponse>('/api/catalog/articles/filters')
const { data: posts, status, error, refresh } = await useFetch<ListResponse<ArticleItem>>('/api/catalog/articles', { query })
const options = computed(() => [{ label: 'تمامی مقالات', value: 'all' }, ...(filters.value?.data.categories || []).map(x => ({ label: x.name, value: x.name }))])
</script>
<template>
  <div><BlogHero />
    <UContainer class="py-10 space-y-6">
      <div class="flex flex-wrap gap-3"><USelect v-model="category" :items="options" aria-label="دسته‌بندی مقاله" class="min-w-52" /><UInput v-model="search" maxlength="100" placeholder="جست‌وجوی مقالات" aria-label="جست‌وجوی مقالات" /></div>
      <p v-if="filterError">دسته‌بندی‌ها دریافت نشدند. <UButton variant="ghost" @click="retryFilters()">تلاش دوباره</UButton></p>
      <div v-if="error" role="alert">دریافت مقالات ناموفق بود. <UButton @click="refresh()">تلاش دوباره</UButton></div>
      <div v-else-if="status === 'pending'" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"><UIBlogCard v-for="n in 3" :key="n" is-loading /></div>
      <div v-else-if="posts?.data.length" class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"><UIBlogCard v-for="post in posts.data" :key="post.id" :title="post.title" :description="post.excerpt" :image="catalogImage(post.image_url || post.cover_image)" :date="post.published_at || undefined" :badge="post.category?.name" :to="'/blog/' + encodeURIComponent(post.slug)" /></div>
      <p v-else>مقاله‌ای پیدا نشد.</p>
      <div v-if="page > 1 || (posts?.meta.total_pages || 0) > 1" class="flex justify-center gap-3"><UButton :disabled="page <= 1 || status === 'pending'" @click="page--">قبلی</UButton><span>{{ page }}</span><UButton :disabled="status === 'pending' || page >= (posts?.meta.total_pages || 1)" @click="page++">بعدی</UButton></div>
    </UContainer>
  </div>
</template>
