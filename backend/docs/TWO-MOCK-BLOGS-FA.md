# نمایش آزمایشی دو مقاله بلاگ منشور پلاس

در محیط Staging دو مقاله غیرواقعی برای تأیید CMS ثبت شده است. این محتوا در سایت اصلی منشور پلاس منتشر نشده است.

## آدرس‌های مشاهده

- فهرست UI آزمایشی: https://manshoorplus-auth-staging.vercel.app/preview/blog
- جزئیات مقاله هوش مصنوعی: https://manshoorplus-auth-staging.vercel.app/preview/blog?slug=ai-beginners-guide-demo
- جزئیات مقاله Python: https://manshoorplus-auth-staging.vercel.app/preview/blog?slug=python-for-beginners-demo
- API لیست: https://manshoorplus-auth-staging.vercel.app/api/v1/articles?locale=fa
- API جزئیات: `/api/v1/articles/{slug}?locale=fa`

فایل محتوا: `fixtures/staging_two_blog_posts.json` (منبع قابل بازتولید Mock Data). این فایل شامل هیچ JWT یا Secret نیست.

## Nuxt — تحویل به همکار

- `integrations/nuxt4/app/pages/blog/index.vue` — فهرست بلاگ با `useFetch('/api/mp/articles')`، حالت‌های Loading/Error/Empty
- `integrations/nuxt4/app/pages/blog/[slug].vue` — صفحه جزئیات با `useFetch('/api/mp/articles/{slug}')`
- `integrations/nuxt4/server/api/mp/[...path].ts` — BFF موجود برای دریافت محتوای Public از FastAPI

فایل‌ها نمونه Merge هستند، **نه نصب‌شده در مخزن واقعی فرانت**. مسیرهای فعلی `pages/blog`، SSR، گاردها، SEO و کامپوننت‌های برند موجود باید در مخزن اصلی همکار بررسی و مطابق آن ادغام شوند.

Mock Data در CMS با `data.demo === true` علامت‌گذاری شده است. چون قرارداد عمومی جدید فیلد خام `data` را نشان نمی‌دهد، فقط پیش‌نمایش Staging با فهرست صریح دو Slug آزمایشی آن‌ها را نمایش می‌دهد؛ صفحات نمونه Nuxt تمام مقالات Published را طبق API می‌خوانند.

## APIهایی که برای دو مقاله بررسی می‌شوند

**در Unit Tests** (SQLite ایزوله): `POST /api/v1/admin/content` برای ساخت دو Draft، `GET /api/v1/admin/content/{id}`، `PATCH` برای انتشار/ویرایش/لغو انتشار، `GET /api/v1/admin/content/{id}/revisions`، `GET /api/v1/admin/content`، `DELETE` (حذف نرم)، `POST /restore` (بازیابی)، فیلترها و امنیت دسترسی.

**در Staging E2E**: فهرست Published، Featured، جست‌وجو، صفحه‌بندی، جزئیات هر دو مقاله، پاسخ 404، محافظت مدیریت در برابر درخواست ناشناس، عدم شکست API دوره‌ها و صفحه HTML پیش‌نمایش.

در Staging هنوز حساب Staff با نقش Admin وجود ندارد؛ داده‌های ماک به‌صورت مستقیم و افزایشی به CMS Staging تزریق شده‌اند و یک هویت مصنوعی بدون امکان ورود و تاریخچه `seed_demo` دارند. بنابراین **تست مدیریت با توکن Admin واقعی روی Staging تأیید نمی‌شود**؛ تست کامل این چرخه در Unit Test انجام شده است.

## نکات امنیت و Production

- صفحه `/preview/blog` فقط روی Host محیط آزمایشی شناخته‌شده کار می‌کند و `noindex` دارد.
- Preview فقط محتوای عمومی API را می‌خواند؛ اطلاعات ورود یا JWT در آن وجود ندارد.
- برای متن‌های دریافتی از API از `textContent` و در Vue از Interpolation استفاده شده است، نه `innerHTML` یا `v-html`.
- Headerهای CSP با Nonce، `Cache-Control: no-store` و `X-Robots-Tag` روی صفحه آزمایشی ست می‌شوند.
- برای خروجی تصویری Placeholder گرافیکی استفاده شده است تا به فایل یا Object Storage ساختگی وابسته نباشیم.
- هیچ تغییری روی `manshoorplus.com`، فایل‌های واقعی فرانت یا دیتابیس آکادمی اعمال نشده است.


## فیلترهای بلاگ — قرارداد نهایی

برای بلاگ جدید فقط از `GET /api/v1/articles` استفاده کنید:

```text
GET /api/v1/articles?locale=fa&search=python&category=برنامه‌نویسی%20Python&tag=پایتون&featured=false&sort=newest&page=1&per_page=9
```

فیلترها: `search`، `category`، `tag`، `featured`، `sort`، `page`، `per_page` و `locale`. خروجی `data[]` حاوی اطلاعات کارت مقاله و `meta` حاوی صفحه‌بندی است.

برای گزینه‌های دسته‌بندی و برچسب:

`GET /api/v1/articles/filters?locale=fa`

برای جزئیات و مقالات مرتبط:

`GET /api/v1/articles/{slug}?locale=fa`

خروجی جزئیات `data.body`، فیلدهای SEO، اطلاعات نویسنده، دسته و برچسب و `data.related_articles[]` را دارد. مقالات مرتبط فقط از محتوای Published همان زبان و به‌صورت حداکثر ۳ مورد دریافت می‌شوند.

**توجه:** GETهای قدیمی `/api/v1/content` متعلق به CMS عمومی هستند و برای بخش معرفی، FAQ، بنر و مدرس نیز استفاده می‌شوند؛ بنابراین بدون بررسی مخزن خصوصی فرانت و کلاینت‌های دیگر حذف نشده‌اند. با وجود این، فایل‌های جدید بلاگ و پیش‌نمایش دیگر به GETهای قدیمی مقاله وابسته نیستند.

بک‌اند FastAPI و Nuxt 4 مثال‌های تحویلی در مسیر `integrations/nuxt4` هستند؛ مخزن واقعی فرانت هنوز در دسترس این اتصال GitHub نیست.
