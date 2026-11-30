<script setup lang="ts">
import type { ArticleItem, DetailResponse } from '~/composables/useCatalog'
import { catalogImage } from '~/composables/useCatalog'
const route = useRoute()
const { data, status, error, refresh } = await useFetch<DetailResponse<ArticleItem>>(() => '/api/catalog/articles/' + encodeURIComponent(String(route.params.blog)))
const post = computed(() => data.value?.data)
const image = computed(() => catalogImage(post.value?.image_url || post.value?.cover_image))
useSeoMeta({ title: () => post.value?.seo_title || post.value?.title || 'مقاله', description: () => post.value?.seo_description || post.value?.excerpt || '' })
</script>
<template>
  <UContainer class="py-12 space-y-6" dir="rtl">
    <UButton to="/blog" variant="ghost" icon="i-lucide-arrow-right">تمامی مقالات</UButton>
    <p v-if="status === 'pending'" role="status">در حال دریافت مقاله...</p>
    <div v-else-if="error" role="alert">مقاله دریافت نشد. <UButton @click="refresh()">تلاش دوباره</UButton></div>
    <article v-else-if="post" class="mx-auto max-w-4xl space-y-5">
      <UBadge v-if="post.category">{{ post.category.name }}</UBadge><h1 class="text-3xl font-bold leading-relaxed">{{ post.title }}</h1>
      <img v-if="image" :src="image" :alt="post.image_alt || post.title" class="w-full rounded-xl object-cover max-h-96" />
      <p class="whitespace-pre-wrap leading-9">{{ post.body || post.excerpt }}</p>
    </article>
  </UContainer>
</template>
