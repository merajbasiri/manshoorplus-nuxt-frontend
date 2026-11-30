# API استاندارد مقالات منشور پلاس — v0.6.0

این API به **همان FastAPI و همان CMS موجود** اضافه شده است؛ ساختار قدیمی \`/api/v1/content\` و تمام Endpointهای Auth، Course و Admin بدون تغییر باقی مانده‌اند. **Migration یا جدول جدید لازم نیست.**

## Endpointهای عمومی

| Method | Endpoint | پاسخ |
|---|---|---|
| GET | \`/api/v1/articles\` | \`success\`، \`message\`، \`data[]\`، \`meta\`، \`links\` |
| GET | \`/api/v1/articles/{slug}\` | \`success\`، \`message\`، \`data\`؛ شامل متن کامل و SEO |
| GET | \`/api/v1/articles/filters\` | \`data.categories[]\` و \`data.tags[]\` به‌صورت آبجکت |

Base URL محیط آزمایشی:
\`https://manshoorplus-auth-staging.vercel.app\`

فیلترهای \`GET /api/v1/articles\`:

- \`page\`: از ۱، مقدار پیش‌فرض ۱
- \`per_page\`: از ۱ تا ۱۰۰، مقدار پیش‌فرض ۱۰
- \`locale\`: مانند \`fa\`، \`en\` (پیش‌فرض \`fa\`)
- \`search\`: جست‌وجو در عنوان، خلاصه و Slug (حداکثر ۱۰۰ کاراکتر)؛ \`q\` نیز برای سازگاری پذیرفته می‌شود
- \`category\`: نام دقیق دسته‌بندی، مثل \`هوش مصنوعی\`
- \`tag\`: متن دقیق یک برچسب، مثل \`پایتون\`
- \`featured\`: \`true\` یا \`false\`
- \`sort\`: \`default\`، \`newest\`، \`oldest\`، \`title_asc\` یا \`title_desc\`

فقط مقاله‌های **Published** که تاریخ انتشارشان رسیده و Soft Delete نشده‌اند در خروجی عمومی دیده می‌شوند. فیلترها در دیتابیس، **پیش از Pagination** اعمال می‌شوند.

## نمونه خروجی با دو مقاله آزمایشی

\`\`\`json
{
  "success": true,
  "message": "Articles retrieved successfully",
  "data": [
    {
      "id": "a1130ba0-474d-4f85-93b2-dd1fac2f0011",
      "title": "هوش مصنوعی چیست و از کجا یادگیری آن را شروع کنیم؟",
      "slug": "ai-beginners-guide-demo",
      "excerpt": "اگر تازه وارد دنیای هوش مصنوعی شده‌اید...",
      "cover_image": null,
      "status": "published",
      "reading_time": 4,
      "views_count": null,
      "author": { "id": null, "name": null, "avatar": null },
      "category": { "id": null, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی" },
      "tags": [
        { "id": null, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی" },
        { "id": null, "name": "یادگیری ماشین", "slug": "یادگیری-ماشین" },
        { "id": null, "name": "پرامپت‌نویسی", "slug": "پرامپت-نویسی" }
      ],
      "published_at": "2026-11-15T14:04:43.339Z",
      "created_at": "2026-11-15T14:04:43.339Z",
      "updated_at": "2026-11-15T14:04:43.339Z"
    }
  ],
  "meta": {
    "current_page": 1, "per_page": 1, "total": 2, "total_pages": 2,
    "has_next": true, "has_prev": false
  },
  "links": {
    "self": "/api/v1/articles?page=1&per_page=1",
    "first": "/api/v1/articles?page=1&per_page=1",
    "prev": null,
    "next": "/api/v1/articles?page=2&per_page=1",
    "last": "/api/v1/articles?page=2&per_page=1"
  }
}
\`\`\`

این **نمونه ساختار** است؛ متن کامل \`excerpt\` و زمان‌های دقیق از دیتابیس خوانده می‌شود. \`links\` آدرس نسبی API هستند و فیلترهای اعمال‌شده را در Query حفظ می‌کنند. برای نتیجه صفر، \`total_pages=1\` در نظر گرفته شده تا \`first/last\` همیشه صفحه ۱ معتبر را نشان دهند.

## تفاوت با JSON ارسالی

- \`id\`: در CMS فعلی UUID واقعی است، نه شناسه عددی ۱۰۱.
- \`author\`: نویسنده مقاله با سازنده/ویرایشگر CMS یکی نیست؛ بدون ثبت اطلاعات نویسنده در \`data.author\` یا \`data.author_name\`، اطلاعات نویسنده \`null\` است.
- \`category.id\` و \`tags[].id\`: چون جدول Taxonomy مستقل نداریم، \`null\` هستند؛ \`slug\` از نام استانداردسازی می‌شود.
- \`reading_time\`: از \`data.read_time_minutes\` خوانده می‌شود؛ اگر ثبت نشده باشد \`null\` است.
- \`views_count\`: فقط در صورت وجود مقدار واقعی ثبت‌شده در \`data.views_count\` نمایش داده می‌شود؛ بازدیدشماری خودکار هنوز وجود ندارد و داده‌ای اختراع نمی‌شود.
- \`cover_image\`: از \`image_url\` موجود خوانده می‌شود و ممکن است \`null\` باشد.
- \`published_at\`، \`created_at\` و \`updated_at\`: رشته ISO 8601 در UTC با انتهای \`Z\` هستند.

برای ثبت نویسنده هنگام ایجاد یا ویرایش محتوا توسط Admin (بدون جدول یا Migration جدید)، از \`data.author\` به شکل زیر استفاده کنید. این اطلاعات باید واقعی و قابل‌تأیید باشند:

\`\`\`json
{
  "data": {
    "category": "هوش مصنوعی",
    "tags": ["آموزش", "پرامپت‌نویسی"],
    "read_time_minutes": 6,
    "author": {
      "id": null,
      "name": "نام واقعی نویسنده",
      "avatar": "/images/authors/author.webp"
    }
  }
}
\`\`\`

اگر \`id\` نویسنده واقعاً وجود ندارد، آن را وارد نکنید یا \`null\` بگذارید. به‌منظور امنیت، نمایش \`author.email\` و اطلاعات Editor در API عمومی مجاز نیست.

## جزئیات مقاله

\`GET /api/v1/articles/ai-beginners-guide-demo?locale=fa\`

علاوه بر فیلدهای بالا، \`data\` حاوی \`body\`، \`image_alt\`، \`seo_title\`، \`seo_description\`، \`featured\`، \`locale\` و \`related_articles[]\` است. مقالات مرتبط حداکثر ۳ مورد Published از زبان یکسان هستند؛ ابتدا دسته‌بندی مشابه و در صورت نبود نتیجه، آخرین مقالات همان زبان انتخاب می‌شوند. اطلاعات محرمانه CMS و متن کامل مقالات مرتبط در این لیست وجود ندارد.

## Nuxt/Nitro

فقط از Origin فرانت استفاده کنید؛ BFF خصوصی موجود درخواست‌ها را به FastAPI هدایت می‌کند:

- \`GET /api/mp/articles\`
- \`GET /api/mp/articles/filters\`
- \`GET /api/mp/articles/{slug}\`

نمونه TypeScript در \`integrations/nuxt4/app/composables/useArticlesApi.ts\` موجود است. این کد **تحویلی برای همکار فرانت‌اند** است و در مخزن واقعی Nuxt سایت اصلی هنوز ادغام نشده است.

## Production / SEO / Security

- فقط GET عمومی؛ Admin CMS از احراز هویت قبلی استفاده می‌کند.
- Pagination محدود؛ تمام فیلترها با Queryهای ORM پارامتری ارسال می‌شوند.
- Draft، Archive، Deleted و Future Published منتشر نمی‌شوند.
- Cache-Control عمومی در موفقیت ۲۰۰ با عمر کوتاه (حدود ۳۰ ثانیه)؛ پاسخ‌های مدیریت no-store.
- هیچ اطلاعات محرمانه کاربران، رمز، JWT یا Client Secret نمایش داده نمی‌شود.
- ساخت جدول نویسندگان/Taxonomy و سیستم واقعی شمارش بازدید **موضوع توسعه بعدی است** و نباید با این DTO نمایشی اشتباه گرفته شود.
- روی \`manshoorplus.com\` هیچ تغییری اعمال نمی‌شود؛ همه تست‌های آنلاین فقط در Staging اجرا می‌شوند.


## یکپارچه‌سازی نسخه جدید بلاگ

فایل‌های `integrations/nuxt4/app/pages/blog/index.vue` و `[slug].vue` اکنون **فقط** از `/api/mp/articles` استفاده می‌کنند و از Responseهای قدیمی `/api/mp/content` برای بلاگ استفاده نمی‌کنند. صفحه جزئیات عنوان و توضیحات SEO، Open Graph، تصویر، تاریخ، نویسنده، برچسب‌ها و مقالات مرتبط را از Response جدید نمایش می‌دهد. محتوای متنی با Interpolation امن رندر می‌شود، نه `v-html`.

برای Slugهای آزمایشی با پسوند `-demo`، صفحه نمونه Nuxt از `noindex,nofollow` استفاده می‌کند. مسیرهای اصلی عمومی باید در فرانت واقعی با معماری SSR و Routeهای موجود ادغام شوند.

**حذف GETهای قدیمی:** فقط استفاده داخلی بلاگ از آن‌ها حذف شده است. خود Endpointهای `/api/v1/content` به دلیل نیاز CMS سایر صفحات و سازگاری Backward فعلاً حذف نشده‌اند. همچنین حذف Branchهای قبلی GitHub تا زمان تأیید وابستگی‌های Deployment و دسترسی به عملیات حذف Branch انجام نمی‌شود.


---

## همسان‌سازی فیلد تصویر مقالات با دوره‌ها (الحاقی، بدون Migration)

فهرست `GET /api/v1/articles` و جزئیات `GET /api/v1/articles/{slug}` اکنون علاوه بر فیلد قبلی `cover_image`، دو نام جدید `image` و `image_url` را از همان مقدار واقعی `cms_content.image_url` برمی‌گردانند:

```json
{
  "title": "آموزش هوش مصنوعی",
  "image": "https://images.example.org/verified-article.webp",
  "image_url": "https://images.example.org/verified-article.webp",
  "cover_image": "https://images.example.org/verified-article.webp",
  "category": {"id": null, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی"}
}
```

این URL صرفاً **نمونه قرارداد** است؛ هیچ تصویر آزمایشی به دیتابیس افزوده نشده است. اگر مقاله تصویر ثبت‌شده نداشته باشد، هر سه فیلد `null` هستند. تصویر و `data.category` از API مدیریت محتوا قابل ثبت و ویرایش هستند؛ API آپلود فایل در این تغییر ایجاد نشده است.

Category مقاله از قبل در `data.category` نگهداری شده و هم در لیست و هم در جزئیات وجود دارد. برای دریافت گزینه‌ها: `GET /api/v1/articles/filters?locale=fa` و برای فیلتر: `GET /api/v1/articles?category=هوش%20مصنوعی`. مقدار `name` دسته‌بندی را در Query بفرستید؛ `slug` فقط برای نمایش و پیوندهای مرتبط است. دسته‌بندی‌ها از مقالات Published همان زبان و دارای دسترسی عمومی استخراج می‌شوند و با Pagination/جست‌وجو ترکیب می‌شوند.

**سازگاری:** `cover_image` همچنان حفظ شده است. TypeScript مربوط به Nuxt در `integrations/nuxt4/app/composables/useArticlesApi.ts` به‌روز شده است. هیچ تغییر Schema برای جدول مقالات لازم نیست.

**وضعیت داده:** در بررسی Neon Staging، دو مقاله آزمایشی Category دارند ولی `image_url` هر دو `null` است. برای نمایش واقعی عکس باید URL عکس واقعی و مجاز با API مدیریت ثبت شود؛ تصویر ساختگی به دیتابیس ننویسید.
