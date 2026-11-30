# راهنمای اتصال Backend منشور پلاس به Nuxt 4 / Nitro

این پوشه یک **Handoff واقعی کد** برای همکار فرانت‌اند است؛ پروژه Nuxt اصلی در این مخزن موجود نیست. قبل از Copy، مسیرهای سرور، ابزارهای احراز هویت و Storeهای موجود فرانت بررسی شوند تا Route تکراری ساخته نشود.

## وضعیت معماری

```text
Browser
  | /api/mp/auth/login   (email + password)
  | /api/mp/auth/me      (only user info, no tokens)
  | /api/mp/courses      (public)
  v
Nuxt / Nitro BFF [same origin as frontend]
  - validates request Origin on all POST/DELETE
  - sets Secure + HttpOnly + SameSite=Lax, host-only cookies
  - sends JWT to FastAPI only in Authorization / X-Refresh-Token headers
  - rotates Refresh JWT on demand
  v
FastAPI Staging: https://manshoorplus-auth-staging.vercel.app
  | /auth/login, /auth/register, /auth/me
  | /auth/refresh, /auth/logout, /auth/logout-all
  | /auth/sessions, DELETE /auth/sessions/{id}
  | /api/v1/admin/auth/login, /api/v1/admin/auth/me
  | /api/v1/courses, /api/v1/courses/{slug}[/sessions]
  v
Neon PostgreSQL (existing auth tables)
```

## ۱. فایل‌های آماده

- `server/api/mp/[...path].ts` — یک Handler مجاز/Allowlisted برای APIهای Auth و Course؛ بدون Open Proxy.
- `app/composables/useManshoorAuth.ts` — State کاربر، Loading، Error، Login و Logout؛ **بدون نگهداری JWT در JavaScript**.

این فایل‌ها را **پس از بررسی ساختار پروژه فعلی** در مسیر متناظر Nuxt 4 کپی کنید. اگر فرانت از Nuxt 3 یا مسیرهای مخصوص خودش استفاده می‌کند، آن‌ها را مطابق Stack واقعی تطبیق دهید و از جایگزینی کورکورانه `nuxt.config.ts` خودداری کنید.

در `nuxt.config.ts` موجود، فقط کلیدهای خصوصی زیر را با حفظ بقیه تنظیمات به `runtimeConfig` اضافه کنید:

```typescript
export default defineNuxtConfig({
  runtimeConfig: {
    manshoorBackendOrigin: '',
    manshoorRefreshCookieSeconds: 604800,
  },
})
```

> این یک **قطعه تنظیمات برای Merge** است؛ فایل فعلی را بازنویسی نکنید.

در Environment سرور Nuxt (نه در `runtimeConfig.public` و نه با کلید `NUXT_PUBLIC_*`):

```dotenv
NUXT_MANSHOOR_BACKEND_ORIGIN=https://manshoorplus-auth-staging.vercel.app
NUXT_MANSHOOR_REFRESH_COOKIE_SECONDS=604800
```

مقدار زمان Refresh Cookie باید با `SESSION_LIFETIME_DAYS` در FastAPI هماهنگ باشد. برای این ادغام **DATABASE_URL و JWT_SECRET_KEY** نباید به همکار فرانت‌اند داده شود.

## ۲. قرارداد سمت مرورگر (فقط با Origin فرانت)

| Method | URL (Nuxt، نه Vercel Backend) | کاربرد | نتیجه |
|---|---|---|---|
| POST | `/api/mp/auth/register` | ثبت‌نام | `201`، `{user,expires_in}` |
| POST | `/api/mp/auth/login` | ورود عادی | `200`، `{user,expires_in}` |
| POST | `/api/mp/auth/admin-login` | ورود کارکنان | `200`، `{user,expires_in}` |
| GET | `/api/mp/auth/me` | پروفایل، Refresh خودکار هنگام انقضا | `200`، `user` |
| GET | `/api/mp/auth/admin-me` | وضعیت و نقش کاربر پنل | `200`، `user.role` |
| POST | `/api/mp/auth/refresh` | Refresh دستی (اختیاری) | `200`، `{user,expires_in}` |
| POST | `/api/mp/auth/logout` | خروج از دستگاه فعلی | `204` |
| POST | `/api/mp/auth/logout-all` | خروج همه نشست‌های کاربر | `204` |
| GET | `/api/mp/auth/sessions` | فهرست نشست‌ها بدون Token Hash | `200` |
| DELETE | `/api/mp/auth/sessions/{uuid}` | ابطال یک نشست متعلق به کاربر | `204` |
| GET | `/api/mp/courses` | دوره‌ها و فیلترها | `200` |
| GET | `/api/mp/courses/{slug}` | جزئیات دوره | `200` |
| GET | `/api/mp/courses/{slug}/sessions` | نوبت‌های باز | `200` |
| GET | `/api/mp/content?content_type=faq&locale=fa` | فهرست محتوای منتشرشده | `200` |
| GET | `/api/mp/content/{type}/{slug}?locale=fa` | جزئیات محتوای منتشرشده | `200` |
| GET | `/api/mp/admin/content` | فهرست CMS برای مدیر | `200` |
| POST | `/api/mp/admin/content` | ایجاد محتوا | `201` |
| GET | `/api/mp/admin/content/{id}` | جزئیات مدیریت | `200` |
| PATCH | `/api/mp/admin/content/{id}` | ویرایش/انتشار | `200` |
| DELETE | `/api/mp/admin/content/{id}` | حذف نرم | `204` |
| POST | `/api/mp/admin/content/{id}/restore` | بازیابی به Draft | `200` |
| GET | `/api/mp/admin/content/{id}/revisions` | تاریخچه ویرایش | `200` |

Tokenها فقط توسط Nitro در HttpOnly Cookieهای **host-only** و با `Secure` در محیط Production نگهداری می‌شوند. در Response JSON برای مرورگر هیچ `access_token` یا `refresh_token` برگردانده نمی‌شود. Cookieها روی `Path=/` هستند تا SSR بتواند درخواست اولیه را ببیند؛ مقدار `Domain` تعیین نمی‌شود.

## ۳. مثال استفاده در فرم ورود (Nuxt Vue)

```vue
<script setup lang="ts">
const auth = useManshoorAuth()
const email = ref('')
const password = ref('')
const submitting = ref(false)
const loginError = ref('')

async function submitLogin() {
  if (submitting.value) return
  submitting.value = true
  loginError.value = ''
  try {
    await auth.login(email.value, password.value)
    await navigateTo('/profile')
  } catch {
    loginError.value = 'ورود انجام نشد؛ دوباره تلاش کنید'
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <form @submit.prevent="submitLogin">
    <label>ایمیل <input v-model="email" type="email" autocomplete="username" required></label>
    <label>رمز عبور <input v-model="password" type="password" autocomplete="current-password" required></label>
    <button type="submit" :disabled="submitting">
      {{ submitting ? 'در حال ورود...' : 'ورود' }}
    </button>
    <p v-if="loginError" role="alert">{{ loginError }}</p>
  </form>
</template>
```

## ۴. دریافت دوره‌ها با Loading / Error / Empty / Success

```vue
<script setup lang="ts">
type Course = { id: string; slug: string; title: string; summary: string }
const { data, status, error, refresh } = await useFetch<{
  items: Course[]; total: number; page: number; page_size: number
}>('/api/mp/courses', { key: 'manshoor-courses' })
</script>

<template>
  <p v-if="status === 'pending'">در حال بارگذاری دوره‌ها...</p>
  <div v-else-if="error">
    <p role="alert">دریافت دوره‌ها با مشکل مواجه شد.</p>
    <button @click="refresh()">تلاش دوباره</button>
  </div>
  <p v-else-if="!data?.items?.length">فعلاً دوره‌ای برای نمایش موجود نیست.</p>
  <ul v-else>
    <li v-for="course in data.items" :key="course.id">
      <NuxtLink :to="'/courses/' + course.slug">{{ course.title }}</NuxtLink>
    </li>
  </ul>
</template>
```

## ۵. مدیریت انقضا و نشست

- Access JWT در FastAPI برابر `900` ثانیه است؛ Refresh JWT تا پایان نشست (پیش‌فرض ۷ روز) معتبر است.
- زمانی که درخواست شخصی با Access منقضی شده `401` می‌گیرد، Nitro یک بار Refresh می‌کند، جفت Token جدید را در Cookie جایگزین می‌کند و درخواست اصلی را **فقط یک بار** تکرار می‌کند.
- درخواست‌های هم‌زمان در **یک Instance** با Single-Flight داخلی یکسان‌سازی می‌شوند. **در چند Instance یا چند Tab، رقابت Refresh ممکن است باقی بماند**. قبل از استفاده تجاری، مکانیزم نشست مرکزی/قفل توزیع‌شده و سناریوی Multi-tab را تکمیل و تست کنید؛ توکن قدیمیِ باطل‌شده را نباید بی‌دلیل دوباره ارسال کرد.
- برای وضعیت کاربر بعد از Hydration از `auth.load()` داخل `onMounted` یا `useFetch('/api/mp/auth/me', { server: false })` استفاده کنید. اگر از SSR داخلی برای `auth/me` استفاده شود و Refresh رخ دهد، Cookieهای Set-Cookie ممکن است به پاسخ HTML اصلی منتقل نشوند؛ پس Refresh خودکار در مسیر SSR را جداگانه یکپارچه‌سازی و تست کنید.
- در صفحه‌های خصوصی `routeRules` کش یا `prerender` فعال نکنید.
- روی خطاهای `401`, `409`, `429` و `502` State مناسب و پیام غیرحساس نشان دهید؛ از حلقه بی‌پایان Refresh جلوگیری کنید.

## ۶. نکات امنیتی

- تمام POST/DELETE های Nuxt BFF علاوه بر `SameSite=Lax` با بررسی سخت‌گیرانه `Origin` کنترل می‌شوند. `Origin` مفقود، متفاوت یا `Sec-Fetch-Site: cross-site` رد می‌شود. هنگام کار با دامنه و Reverse Proxy واقعی این مورد را تست کنید.
- هیچ Endpoint عمومی برای مدیریت دوره، کارکنان یا دسترسی دلخواه به Backend وجود ندارد؛ فقط مسیرهای دقیق فهرست‌شده در Allowlist عبور می‌کنند.
- `localStorage`, `sessionStorage`, Pinia و Payload SSR نباید حاوی JWT باشند.
- CORS به اتصال Browser → FastAPI نیاز نیست؛ همه درخواست‌های مرورگر به Origin همان Nuxt ارسال می‌شوند.
- برای Production، Rate Limiting در لبه، CSP، محدودیت Body، لاگ بدون داده حساس، تست چند Tab/Device و پایش نشست‌ها ضروری است.
- هیچ Table یا Migration تازه‌ای برای این مرحله لازم نیست؛ تمام نشست‌ها از `auth_sessions` فعلی استفاده می‌کنند.
- سرور FastAPI فعلاً محیط **Staging** است؛ تغییرات روی سایت اصلی بدون تأیید و تست انجام نشود.

## ۷. تست‌های تحویل

۱. تنظیمات RuntimeConfig روی سرور Nuxt؛ `NUXT_PUBLIC_*` برای آدرس خصوصی یا Secret تنظیم نشده باشد.
۲. باز کردن GET `/api/mp/courses` در دامنه Nuxt؛ دریافت 200/لیست دوره‌ها.
۳. درخواست Login از همان Origin؛ بررسی `Set-Cookie` با `HttpOnly`, `Secure` (HTTPS), `SameSite=Lax` و بدون Domain؛ JSON فاقد JWT.
۴. GET `/api/mp/auth/me` با Cookie؛ 200؛ بدون Cookie باید 401.
۵. تست Refresh پس از انقضای Access؛ سپس `/auth/me` دوباره 200.
۶. POST Logout؛ هر دو Cookie حذف شوند، نشست DB باطل، GET Me برابر 401.
۷. تست خروج از همه نشست‌ها روی دو دستگاه.
۸. درخواست POST با `Origin` غیرمعتبر باید 403؛ URLهای خارج از Allowlist باید 404.
۹. بررسی خروجی Build/TypeScript و تست Mobile/SSR در پروژه واقعی Nuxt.
۱۰. تست هم‌زمان دو Refresh در چند Instance و Multi-tab قبل از Production؛ ثبت ریسک یا استفاده از Session Store مرکزی.

**هشدار وضعیت:** این Adapter به عنوان منبع راهنمای ادغام در مخزن Backend قرار گرفته است، نه در Repository خصوصی Frontend. تا زمانی که کد فرانت واقعی بررسی، کپی و Build نشده، «فرانت متصل شد» اعلام نکنید.


## CMS (نسخه 1)

برای قرارداد کامل CMS، انواع محتوا، فیلدها، امنیت و نمونه Payload به `docs/CMS-API-FA.md` مراجعه کنید. مسیرهای عمومی فقط محتوای منتشرشده را می‌دهند؛ مسیرهای `/admin/content` نیازمند نشست معتبر و نقش `admin` در FastAPI هستند. BFF از طریق Cookie HttpOnly توکن را به‌صورت سرور-به-سرور می‌فرستد.

محتوای FAQ، بنر، معرفی، مقاله و مدرس با یک قرارداد versioned و `locale` مستقل مدیریت می‌شوند. متن خام HTML رد می‌شود و فرانت نباید body را با `v-html` بدون Sanitizer نمایش دهد. این نسخه URL تصویر را مدیریت می‌کند، اما Upload فایل ندارد چون Storage تأییدشده‌ای در Backend موجود نبود.


## پیش‌نمایش دو بلاگ آزمایشی Staging

برای بررسی حالت‌های Loading/Error/Empty و نمایش دو مقاله آزمایشی از CMS، دو صفحه نمونه Nuxt اضافه شده است:
- `app/pages/blog/index.vue` — لیست و کارت مقاله‌ها
- `app/pages/blog/[slug].vue` — صفحه جزئیات

هر دو از Nitro BFF موجود `/api/mp/content` داده می‌گیرند و فقط رکوردهای `data.demo === true` را نشان می‌دهند. از این دو فایل برای Merge در فرانت اصلی استفاده کنید؛ هیچ فایل فرانت اصلی در این مخزن وجود ندارد و نباید Routeهای موجود را بی‌بررسی جایگزین کنید.

برای مشاهده فوری قبل از اتصال مخزن فرانت، پیش‌نمایش مستقل HTML در `https://manshoorplus-auth-staging.vercel.app/preview/blog` قرار دارد؛ این صفحه به API واقعی Staging متصل است، نه به Nuxt اصلی. توضیح جزئیات در `docs/TWO-MOCK-BLOGS-FA.md`.


## قرارداد جدید خروجی مقالات — v0.6

برای مقالات یک API خواندنی جدید اضافه شده که به صورت `{success,message,data,meta,links}` پاسخ می‌دهد و APIهای قدیمی `/content` را تغییر نمی‌دهد.

- `GET /api/mp/articles?page=1&per_page=10&locale=fa`
- `GET /api/mp/articles/filters?locale=fa`
- `GET /api/mp/articles/{slug}?locale=fa`

TypeScript و نمونه composable را در `app/composables/useArticlesApi.ts` ببینید. قرارداد رسمی و فیلدهای Nullable در `docs/ARTICLES-API-FA.md` هستند. در فرانت واقعی، `data` را به‌عنوان آرایه مقالات و `meta` را برای صفحه‌بندی استفاده کنید. این فایل‌ها فقط آماده ادغام‌اند و در مخزن خصوصی Nuxt اصلی اجرا نشده‌اند.


## جزئیات بلاگ — قرارداد یکپارچه (Articles API)

از این نسخه به بعد، کد نمونه بلاگ و جزئیات آن فقط از DTO جدید مقاله استفاده می‌کند:

- `GET /api/mp/articles?page=1&per_page=9&locale=fa`
- `GET /api/mp/articles/filters?locale=fa`
- `GET /api/mp/articles/{slug}?locale=fa`

- `app/pages/blog/index.vue`: فیلترهای سمت سرور، Loading Skeleton، Error، Empty، لیست مقالات، تصویر کاور و Pagination با `meta`
- `app/pages/blog/[slug].vue`: محتوای کامل `body`، نویسنده، تاریخ، مدت مطالعه، برچسب‌ها، SEO پویا و `related_articles[]`
- `app/composables/useArticlesApi.ts`: انواع TypeScript مطابق JSON نهایی

این فایل‌ها **Reference Implementation** هستند، نه فایل‌های نصب‌شده در سایت اصلی. مسیرها و کامپوننت‌های فعلی فرانت را قبل از Merge بررسی کنید. Endpointهای Legacy `/api/mp/content` برای FAQ، About، Banner و Instructor همچنان حفظ می‌شوند.


## ۵. کاتالوگ دوره‌ها با قرارداد هم‌فرمت مقالات (v2)

مسیر قدیمی `/api/mp/courses` برای سازگاری حفظ شده است. برای UI جدید دوره‌ها از API نسخه ۲ استفاده کنید:

| Method | URL در Nuxt | کاربرد |
|---|---|---|
| GET | `/api/mp/v2/courses` | فهرست، جست‌وجو، فیلتر و Pagination |
| GET | `/api/mp/v2/courses/filters` | گزینه‌های سطح، شیوه برگزاری، شهر و مرتب‌سازی |
| GET | `/api/mp/v2/courses/{slug}` | جزئیات، سرفصل‌ها، نوبت‌ها و دوره‌های مرتبط |
| GET | `/api/mp/v2/courses/{slug}/sessions` | نوبت‌های قابل ثبت‌نام |

پاسخ فهرست مانند مقالات دارای `success`، `message`، `data`، `meta` و `links` است. فیلترها عبارت‌اند از `page`، `per_page`، `search` یا `q`، `level`، `mode`، `city` و `sort`.

Composable تایپ‌شده در این مخزن:
`app/composables/useCoursesApi.ts`

نمونه استفاده:

```typescript
const coursesApi = useCoursesApi()

const [filters, result] = await Promise.all([
  coursesApi.filters(),
  coursesApi.list({
    page: 1,
    per_page: 10,
    level: 'beginner',
    mode: 'online',
    sort: 'newest',
  }),
])

const course = await coursesApi.detail('python-foundations-demo')
```

نمونه نمایش وضعیت‌های UI:

```typescript
const coursesApi = useCoursesApi()
const data = ref<CourseListResponse | null>(null)
const loading = ref(false)
const errorMessage = ref('')

async function loadCourses() {
  loading.value = true
  errorMessage.value = ''
  try {
    data.value = await coursesApi.list({ page: 1, per_page: 10 })
  } catch {
    errorMessage.value = 'دریافت دوره‌ها ناموفق بود'
  } finally {
    loading.value = false
  }
}
```

هنگام تغییر فیلتر، مقدار `page` را به ۱ برگردانید. برای حالت Empty، آرایه `data` را بررسی کنید. این کاتالوگ عمومی است و JWT لازم ندارد؛ ثبت درخواست هنرجو همچنان از endpoint موجود `POST /api/v1/registrations` انجام می‌شود.
