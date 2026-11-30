<script setup lang="ts">
import type { ArticleDetailResponse, ArticleSummary } from '../../composables/useArticlesApi'

/** SSR-ready article detail. Never render untrusted CMS HTML with v-html. */
const route = useRoute()
const slug = computed(() => String(route.params.slug ?? ''))
const validSlug = computed(() => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug.value))
if (import.meta.server && !validSlug.value) {
  throw createError({ statusCode: 404, statusMessage: 'مقاله یافت نشد' })
}
const { data: response, status, error, refresh } = await useFetch<ArticleDetailResponse>(
  () => '/api/mp/articles/' + encodeURIComponent(validSlug.value ? slug.value : 'invalid'),
  { key: 'mp-public-blog-detail-v1', query: { locale: 'fa' }, watch: [slug] },
)
if (import.meta.server && error.value && [400, 404].includes(Number(error.value.statusCode))) {
  throw createError({ statusCode: 404, statusMessage: 'مقاله یافت نشد' })
}
const article = computed(() => response.value?.data ?? null)
const related = computed<ArticleSummary[]>(() => article.value?.related_articles ?? [])
const isDemo = computed(() => article.value?.slug.endsWith('-demo') ?? false)

function dateLabel(value: string | null) {
  if (!value) return 'تاریخ نامشخص'
  const date = new Date(value)
  return Number.isNaN(date.valueOf()) ? 'تاریخ نامشخص'
    : new Intl.DateTimeFormat('fa-IR', { year: 'numeric', month: 'long', day: 'numeric' }).format(date)
}

useSeoMeta({
  title: () => article.value?.seo_title || article.value?.title || 'مقالات منشور پلاس',
  description: () => article.value?.seo_description || article.value?.excerpt || 'مقالات آموزشی منشور پلاس',
  ogTitle: () => article.value?.seo_title || article.value?.title || 'منشور پلاس',
  ogDescription: () => article.value?.seo_description || article.value?.excerpt || '',
  ogImage: () => article.value?.cover_image || undefined,
  ogType: 'article',
  twitterCard: 'summary_large_image',
  robots: () => isDemo.value ? 'noindex,nofollow' : 'index,follow',
})
</script>

<template>
  <main dir="rtl" class="mp-article-page">
    <div class="mp-article-wrap">
      <nav aria-label="مسیر صفحه" class="mp-breadcrumb">
        <NuxtLink to="/blog">همه مقالات</NuxtLink><span aria-hidden="true">/</span>
        <span>{{ article?.title || 'جزئیات مقاله' }}</span>
      </nav>
      <div v-if="status === 'pending'" role="status" class="mp-article-state">
        در حال بارگذاری مقاله...
      </div>
      <div v-else-if="error" role="alert" class="mp-article-state">
        <h2>مقاله در دسترس نیست</h2>
        <p>ممکن است مقاله حذف یا منتشر نشده باشد یا ارتباط با سرور قطع شده باشد.</p>
        <button type="button" @click="refresh()">تلاش مجدد</button>
        <NuxtLink to="/blog">بازگشت به بلاگ</NuxtLink>
      </div>
      <div v-else-if="article">
        <article class="mp-article-paper">
          <div class="mp-article-pills">
            <span v-if="article.category" class="mp-article-pill">{{ article.category.name }}</span>
            <span v-if="isDemo" class="mp-article-pill mp-demo-label">محتوای آزمایشی</span>
          </div>
          <h1>{{ article.title }}</h1>
          <p class="mp-article-excerpt">{{ article.excerpt }}</p>
          <div class="mp-article-meta">
            <span v-if="article.author.name">نویسنده: {{ article.author.name }}</span>
            <time v-if="article.published_at" :datetime="article.published_at">{{ dateLabel(article.published_at) }}</time>
            <span v-if="article.reading_time !== null">{{ article.reading_time }} دقیقه مطالعه</span>
            <span v-if="article.views_count !== null">{{ article.views_count }} بازدید</span>
          </div>
          <div v-if="article.cover_image" class="mp-article-cover">
            <img :src="article.cover_image" :alt="article.image_alt || article.title"
              width="1100" height="600" decoding="async" fetchpriority="high">
          </div>
          <div v-else class="mp-article-cover mp-article-fallback" aria-hidden="true">
            <span>✦</span>
          </div>
          <div class="mp-article-body">{{ article.body }}</div>
          <footer v-if="article.tags.length" class="mp-article-tags" aria-label="برچسب‌های مقاله">
            <span v-for="item in article.tags" :key="item.slug" class="mp-article-tag">
              {{ item.name }}
            </span>
          </footer>
        </article>
        <section v-if="related.length" class="mp-related" aria-label="مقالات مرتبط">
          <h2>مقالات دیگر</h2>
          <div class="mp-related-grid">
            <NuxtLink v-for="post in related" :key="post.id"
              :to="'/blog/' + encodeURIComponent(post.slug)" class="mp-related-card">
              <span v-if="post.category" class="mp-related-category">{{ post.category.name }}</span>
              <h3>{{ post.title }}</h3>
              <p>{{ post.excerpt }}</p>
              <span class="mp-related-link">مطالعه مقاله ←</span>
            </NuxtLink>
          </div>
        </section>
      </div>
      <div v-else class="mp-article-state">مقاله‌ای برای نمایش وجود ندارد.</div>
    </div>
  </main>
</template>

<style scoped>
.mp-article-page{min-height:100vh;background:#f7f9fd;color:#172744;font-family:Tahoma,Arial,sans-serif}
.mp-article-wrap{max-width:1110px;margin:0 auto;padding:38px 22px 100px}
.mp-breadcrumb{display:flex;flex-wrap:wrap;gap:12px;align-items:center;color:#647797;font-size:13px;margin-bottom:26px}
.mp-breadcrumb a{color:#2759c9;font-weight:700;text-decoration:none}.mp-breadcrumb span:last-child{overflow-wrap:anywhere}
.mp-article-paper{border:1px solid #e3e9f5;background:white;border-radius:26px;padding:clamp(25px,5vw,65px);box-shadow:0 13px 52px #2138590a}
.mp-article-pills{display:flex;flex-wrap:wrap;gap:10px}.mp-article-pill{display:inline-block;background:#eaf0ff;color:#2353bd;border-radius:30px;padding:8px 14px;font-size:12px;font-weight:800}
.mp-article-pill.mp-demo-label{background:#fff0f3;color:#b22b47}
.mp-article-paper h1{font-size:clamp(29px,4.8vw,49px);line-height:1.63;margin:18px 0;font-weight:900}
.mp-article-excerpt{font-size:17px;line-height:2.25;color:#65728c;margin:0 0 23px}
.mp-article-meta{display:flex;flex-wrap:wrap;gap:16px;color:#6d7d99;font-size:13px;margin:0 0 26px}
.mp-article-cover{border-radius:18px;overflow:hidden;background:linear-gradient(125deg,#193579,#4f68d1);aspect-ratio:16/9}
.mp-article-cover img{width:100%;height:100%;object-fit:cover}.mp-article-fallback{display:flex;align-items:center;justify-content:center;color:#fff}
.mp-article-fallback span{font-size:clamp(60px,12vw,125px);opacity:.85}
.mp-article-body{font-size:16px;line-height:2.6;white-space:pre-line;overflow-wrap:anywhere;color:#2c3f60;margin:33px 0}
.mp-article-tags{border-top:1px solid #ebeff7;padding-top:24px;display:flex;flex-wrap:wrap;gap:10px}
.mp-article-tag{background:#f0f4fb;color:#3564bb;padding:9px 13px;font-size:13px;border-radius:10px}
.mp-related{margin-top:38px}.mp-related h2{font-size:26px;margin-bottom:21px}
.mp-related-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:17px}
.mp-related-card{background:#fff;border:1px solid #e3e9f5;border-radius:18px;display:block;text-decoration:none;color:inherit;padding:24px;box-shadow:0 10px 34px #223b5e0a}
.mp-related-card:hover{border-color:#9bb9ed}.mp-related-category{color:#2b59c5;font-size:12px;font-weight:800}
.mp-related-card h3{font-size:18px;line-height:1.8;margin:12px 0}.mp-related-card p{color:#72819a;font-size:13px;line-height:2.1;overflow-wrap:anywhere}
.mp-related-link{color:#2859c4;font-size:13px;font-weight:800}.mp-article-state{text-align:center;padding:38px;line-height:2.2;background:#fff;border-radius:20px;border:1px dashed #c8d6ed}
.mp-article-state button{border:0;border-radius:10px;padding:10px 17px;background:#285ac9;color:#fff;margin:10px;cursor:pointer}
.mp-article-state a{color:#2656c3;font-weight:700}
@media(max-width:840px){.mp-related-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.mp-article-wrap{padding:23px 15px 65px}.mp-article-paper{border-radius:18px}.mp-related-grid{grid-template-columns:1fr}.mp-article-meta{gap:11px}.mp-article-body{font-size:15px}}
</style>
