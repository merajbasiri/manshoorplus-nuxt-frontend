<script setup lang="ts">
import type { ArticleSummary, ArticleListResponse, ArticleFilterResponse } from '../../composables/useArticlesApi'

/** Public Nuxt 4 example. Uses the definitive /api/mp/articles DTO, not legacy CMS GETs. */
const page = ref(1)
const perPage = 9
const searchInput = ref('')
const search = ref('')
const category = ref('')
const tag = ref('')
const featured = ref<'all' | 'true' | 'false'>('all')
const sort = ref<'default' | 'newest' | 'oldest' | 'title_asc' | 'title_desc'>('default')

const query = computed(() => ({
  locale: 'fa',
  page: page.value,
  per_page: perPage,
  search: search.value || undefined,
  category: category.value || undefined,
  tag: tag.value || undefined,
  featured: featured.value === 'all' ? undefined : featured.value,
  sort: sort.value,
}))
const { data: response, status, error, refresh } = await useFetch<ArticleListResponse>('/api/mp/articles', {
  key: 'mp-public-blog-articles-v1',
  query,
})
const { data: filterResponse, status: filterStatus } = await useFetch<ArticleFilterResponse>('/api/mp/articles/filters', {
  key: 'mp-public-blog-filter-options-v1',
  query: { locale: 'fa' },
})
const articles = computed<ArticleSummary[]>(() => response.value?.data ?? [])
const meta = computed(() => response.value?.meta)
const filters = computed(() => filterResponse.value?.data)

watch([search, category, tag, featured, sort], () => {
  page.value = 1
})
function applySearch() {
  search.value = searchInput.value.trim().slice(0, 100)
}
function clearFilters() {
  searchInput.value = ''
  search.value = ''
  category.value = ''
  tag.value = ''
  featured.value = 'all'
  sort.value = 'default'
  page.value = 1
}
function goToPage(next: number) {
  if (next < 1 || next > (meta.value?.total_pages ?? 1) || next === page.value) return
  page.value = next
}
function dateLabel(value: string | null) {
  if (!value) return 'تاریخ نامشخص'
  const date = new Date(value)
  return Number.isNaN(date.valueOf()) ? 'تاریخ نامشخص'
    : new Intl.DateTimeFormat('fa-IR', { year: 'numeric', month: 'long', day: 'numeric' }).format(date)
}
useSeoMeta({
  title: 'مقالات و آموزش‌ها | منشور پلاس',
  description: 'تازه‌ترین مقالات آموزشی هوش مصنوعی، برنامه‌نویسی و فناوری در منشور پلاس.',
  ogTitle: 'مقالات منشور پلاس',
  ogDescription: 'مقالات آموزشی و محتوای تخصصی منشور پلاس.',
})
</script>

<template>
  <main class="mp-blog" dir="rtl">
    <header class="mp-blog-hero">
      <span class="mp-kicker">MANSHOOR PLUS · KNOWLEDGE</span>
      <h1>مقالات منشور پلاس</h1>
      <p>یادگیری را با مقالات تخصصی و راهنماهای کاربردی ادامه دهید.</p>
    </header>

    <section class="mp-blog-container" aria-label="فهرست مقالات">
      <div class="mp-blog-section-title">
        <div>
          <span class="mp-kicker">بلاگ و آموزش</span>
          <h2>آخرین مقالات</h2>
        </div>
        <span v-if="meta && status !== 'pending'" class="mp-count">{{ meta.total }} مقاله</span>
      </div>

      <div class="mp-blog-filters">
        <form class="mp-search-form" role="search" @submit.prevent="applySearch">
          <label for="mp-blog-search">جست‌وجو در مقالات</label>
          <div class="mp-search-row">
            <input id="mp-blog-search" v-model="searchInput" type="search"
              maxlength="100" placeholder="عنوان یا موضوع مقاله" autocomplete="off">
            <button type="submit">جست‌وجو</button>
          </div>
        </form>
        <label>دسته‌بندی
          <select v-model="category" :disabled="filterStatus === 'pending'">
            <option value="">همه دسته‌بندی‌ها</option>
            <option v-for="item in filters?.categories ?? []" :key="item.slug" :value="item.name">{{ item.name }}</option>
          </select>
        </label>
        <label>برچسب
          <select v-model="tag" :disabled="filterStatus === 'pending'">
            <option value="">همه برچسب‌ها</option>
            <option v-for="item in filters?.tags ?? []" :key="item.slug" :value="item.name">{{ item.name }}</option>
          </select>
        </label>
        <label>ترتیب نمایش
          <select v-model="sort">
            <option value="default">ترتیب پیش‌فرض</option>
            <option value="newest">جدیدترین</option>
            <option value="oldest">قدیمی‌ترین</option>
            <option value="title_asc">عنوان (صعودی)</option>
            <option value="title_desc">عنوان (نزولی)</option>
          </select>
        </label>
        <label>نمایش مقالات
          <select v-model="featured">
            <option value="all">همه مقالات</option>
            <option value="true">فقط مقالات ویژه</option>
            <option value="false">فقط مقالات عادی</option>
          </select>
        </label>
        <button class="mp-clear" type="button" @click="clearFilters">پاک‌کردن فیلترها</button>
      </div>

      <div v-if="status === 'pending'" class="mp-card-grid" role="status" aria-live="polite">
        <div v-for="n in 3" :key="n" class="mp-card mp-skeleton" aria-hidden="true">
          <div class="mp-card-art"></div><div class="mp-card-body"><span></span><span></span><span></span></div>
        </div>
        <span class="mp-sr-only">در حال دریافت مقالات...</span>
      </div>
      <div v-else-if="error" class="mp-state" role="alert">
        <h3>خطا در دریافت مقالات</h3>
        <p>ارتباط با سرور برقرار نشد. لطفاً دوباره تلاش کنید.</p>
        <button type="button" @click="refresh()">تلاش دوباره</button>
      </div>
      <div v-else-if="articles.length === 0" class="mp-state">
        <h3>مقاله‌ای پیدا نشد</h3>
        <p>فیلترها را تغییر دهید یا همه فیلترها را پاک کنید.</p>
        <button type="button" @click="clearFilters">نمایش همه مقالات</button>
      </div>
      <div v-else class="mp-card-grid">
        <NuxtLink v-for="(post, index) in articles" :key="post.id"
          :to="'/blog/' + encodeURIComponent(post.slug)" class="mp-card">
          <div class="mp-card-art" :class="index % 2 ? 'mp-card-alt' : ''">
            <img v-if="post.cover_image" :src="post.cover_image" :alt="post.title" loading="lazy" decoding="async">
            <span v-else class="mp-graphic" aria-hidden="true">✦</span>
            <span v-if="post.category" class="mp-chip">{{ post.category.name }}</span>
          </div>
          <div class="mp-card-body">
            <div class="mp-card-meta">
              <time v-if="post.published_at" :datetime="post.published_at">{{ dateLabel(post.published_at) }}</time>
              <span v-if="post.reading_time !== null">{{ post.reading_time }} دقیقه مطالعه</span>
            </div>
            <h3>{{ post.title }}</h3>
            <p>{{ post.excerpt }}</p>
            <span class="mp-read">مطالعه مقاله ←</span>
          </div>
        </NuxtLink>
      </div>

      <nav v-if="!error && status !== 'pending' && meta && meta.total_pages > 1"
        class="mp-pagination" aria-label="صفحه‌بندی مقالات">
        <button type="button" :disabled="!meta.has_prev" @click="goToPage(page - 1)">قبلی</button>
        <span>صفحه {{ meta.current_page }} از {{ meta.total_pages }}</span>
        <button type="button" :disabled="!meta.has_next" @click="goToPage(page + 1)">بعدی</button>
      </nav>
    </section>
  </main>
</template>

<style scoped>
.mp-blog{background:#fbfcff;min-height:100vh;color:#142443;font-family:Tahoma,Arial,sans-serif}
.mp-blog-hero{background:radial-gradient(circle at 10% 20%,#41599f 0,transparent 34%),linear-gradient(120deg,#102149,#19417f);color:#fff;padding:clamp(45px,8vw,85px) max(22px,calc((100vw - 1080px)/2))}
.mp-kicker{font-size:12px;color:#acc8fb;font-weight:800;letter-spacing:.07em}.mp-blog-hero h1{font-size:clamp(34px,5vw,55px);margin:12px 0;font-weight:900}
.mp-blog-hero p{color:#d1dfff;font-size:16px;line-height:2;margin:0}
.mp-blog-container{max-width:1140px;margin:0 auto;padding:46px 24px 95px}
.mp-blog-section-title{display:flex;justify-content:space-between;align-items:end;margin-bottom:23px}
.mp-blog-section-title h2{font-size:30px;margin:8px 0}.mp-blog-section-title .mp-kicker{color:#3562cb}.mp-count{color:#5d73a0;font-size:13px}
.mp-blog-filters{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;background:#fff;border:1px solid #e2e8f4;border-radius:18px;padding:22px;margin-bottom:29px;align-items:end}
.mp-blog-filters label,.mp-search-form{display:flex;flex-direction:column;gap:9px;font-size:13px;font-weight:700;color:#2f4771}
.mp-blog-filters input,.mp-blog-filters select{width:100%;min-width:0;background:#f9fbff;border:1px solid #cbd9ee;color:#172f59;padding:12px;border-radius:10px;font:inherit;outline-offset:3px}
.mp-search-row{display:flex;gap:8px}.mp-search-row input{flex:1}.mp-blog-filters button,.mp-state button{padding:12px 15px;background:#2456cd;color:#fff;border:0;border-radius:10px;font-weight:700;cursor:pointer;white-space:nowrap}
.mp-blog-filters .mp-clear{background:#edf3ff;color:#2455b9;border:1px solid #cfe0ff}.mp-card-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
.mp-card{display:block;min-width:0;background:#fff;border:1px solid #e3e9f4;border-radius:22px;overflow:hidden;color:inherit;text-decoration:none;box-shadow:0 12px 38px #1633620b;transition:transform .2s,box-shadow .2s}
.mp-card:hover{transform:translateY(-5px);box-shadow:0 20px 48px #16336223}.mp-card:focus-visible{outline:3px solid #3b6dd6;outline-offset:3px}
.mp-card-art{position:relative;height:205px;background:linear-gradient(125deg,#17357e,#4d70d7);display:flex;align-items:center;justify-content:center;overflow:hidden}
.mp-card-alt{background:linear-gradient(125deg,#a31b45,#f06a77)}
.mp-card-art img{width:100%;height:100%;object-fit:cover}.mp-graphic{font-size:76px;color:#fff;opacity:.82}
.mp-chip{position:absolute;right:17px;top:16px;background:#fffffff2;color:#214db0;padding:7px 12px;border-radius:50px;font-weight:700;font-size:12px}
.mp-card-body{padding:24px}.mp-card-meta{display:flex;flex-wrap:wrap;gap:12px;color:#6f809d;font-size:12px}
.mp-card-body h3{font-size:21px;line-height:1.75;margin:13px 0}.mp-card-body p{color:#697992;line-height:2.05;font-size:14px;min-height:70px;margin:0 0 21px}
.mp-read{color:#2459c9;font-size:14px;font-weight:800}.mp-state{background:#fff;border:1px dashed #cbd9ee;padding:38px;border-radius:16px;text-align:center;line-height:2}.mp-state h3{font-size:22px;margin:0}.mp-state p{color:#6a7892}
.mp-pagination{display:flex;justify-content:center;align-items:center;gap:16px;margin-top:30px}.mp-pagination button{padding:10px 17px;background:#fff;border:1px solid #cad8ee;border-radius:10px;color:#1e4aad;cursor:pointer}.mp-pagination button:disabled{opacity:.4;cursor:not-allowed}
.mp-skeleton .mp-card-art,.mp-skeleton .mp-card-body span{background:#e7ecf5;animation:mp-pulse 1.2s ease-in-out infinite alternate}.mp-skeleton .mp-card-body span{display:block;height:15px;margin:14px 0;border-radius:7px}.mp-skeleton .mp-card-body span:nth-child(2){width:75%}.mp-skeleton .mp-card-body span:nth-child(3){width:55%}@keyframes mp-pulse{to{opacity:.45}}
.mp-sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
@media(max-width:990px){.mp-card-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.mp-blog-filters{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:680px){.mp-card-grid,.mp-blog-filters{grid-template-columns:1fr}.mp-blog-container{padding:34px 19px 70px}.mp-search-row{flex-wrap:wrap}.mp-search-row button{flex:1}.mp-blog-section-title h2{font-size:25px}.mp-card-body p{min-height:0}}
</style>
