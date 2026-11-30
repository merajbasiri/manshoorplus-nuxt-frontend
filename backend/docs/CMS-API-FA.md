# مستندات CMS منشور پلاس — نسخه 1

این ماژول به همان FastAPI موجود اضافه شده است؛ احراز هویت، دوره‌ها، ثبت‌نام‌ها و جدول‌های قبلی تغییر ساختاری نکرده‌اند.

## انواع محتوای پشتیبانی‌شده

| نوع | مقدار API | کاربرد |
|---|---|---|
| معرفی مجموعه | `about` | معرفی منشور پلاس، بخش‌ها و مزیت‌ها |
| بنر | `banner` | بنر صفحه اصلی/کمپین و CTA |
| سوال متداول | `faq` | عنوان = پرسش، body = پاسخ |
| مقاله | `article` | عنوان، خلاصه، متن، تصویر و اطلاعات نویسنده |
| مدرس | `instructor` | نام، معرفی، تصویر و مشخصات ساختاریافته در data |

هر رکورد به `locale` و `slug` مستقل تعلق دارد. زبان پیش‌فرض `fa` است؛ کدهای عمومی مانند `en`، `tr` و `fa-IR` نیز پذیرفته می‌شوند. یک slug می‌تواند در زبان دیگری تکرار شود، اما در همان نوع و زبان یکتا است.

## API عمومی (بدون توکن)

- `GET /api/v1/content?content_type=banner&locale=fa&page=1&page_size=20`
- `GET /api/v1/content?content_type=faq&locale=fa`
- `GET /api/v1/content?content_type=article&q=هوش%20مصنوعی`
- `GET /api/v1/content?featured=true`
- `GET /api/v1/content/article/ai-basics?locale=fa`

فقط محتوای `published`، حذف‌نشده و با تاریخ انتشار رسیده برگردانده می‌شود. پاسخ عمومی شامل `created_by`، وضعیت Draft، تاریخ حذف یا Revisionهای مدیریتی نیست.

پاسخ فهرست:
```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20
}
```

محتوای عمومی Cache-Control با `max-age=30` و `s-maxage=60` می‌گیرد. پنل مدیریت `no-store` است.

## API مدیریت (فقط Admin)

تمام مسیرهای زیر نیازمند `Authorization: Bearer <access_token>` هستند و کاربر باید در جدول موجود `staff_access` با `role=admin` و `is_active=true` باشد. نقش `support` اجازه ویرایش محتوا ندارد.

- `GET /api/v1/admin/content` — فهرست Draft/Published/Archived
- `POST /api/v1/admin/content` — ساخت محتوا
- `GET /api/v1/admin/content/{id}` — جزئیات
- `PATCH /api/v1/admin/content/{id}` — ویرایش
- `DELETE /api/v1/admin/content/{id}` — حذف نرم (Soft Delete)
- `POST /api/v1/admin/content/{id}/restore` — بازیابی به Draft
- `GET /api/v1/admin/content/{id}/revisions` — تاریخچه تغییرات

Query فهرست مدیریت: `content_type`, `locale`, `status`, `q`, `include_deleted`, `page`, `page_size`. اندازه صفحه حداکثر 100 است.

## نمونه ساخت بنر

```http
POST /api/v1/admin/content
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
  "content_type": "banner",
  "locale": "fa",
  "slug": "home-hero",
  "title": "آینده را با هوش مصنوعی بساز",
  "summary": "دوره‌ها و مسیرهای یادگیری منشور پلاس",
  "body": "برای مشاهده مسیرهای یادگیری اقدام کنید.",
  "image_url": "https://cdn.example.com/manshoor/home-hero.webp",
  "image_alt": "هنرجویان در حال یادگیری هوش مصنوعی",
  "data": {
    "placement": "home_hero",
    "cta_label": "مشاهده دوره‌ها",
    "cta_url": "/courses",
    "mobile_image_url": "/images/home-hero-mobile.webp"
  },
  "sort_order": 1,
  "is_featured": true,
  "status": "draft"
}
```

برای FAQ از `title` به‌عنوان پرسش و `body` به‌عنوان پاسخ استفاده کنید. برای مدرس می‌توان مشخصاتی مانند `position`، `expertise`، `experience_years` و `social_links` را در `data` نگهداری کرد. ساختارهای مورد نیاز فرانت‌اند باید در پیاده‌سازی نهایی با همکار فرانت هماهنگ شوند.

برای انتشار:
```http
PATCH /api/v1/admin/content/{id}
{"status":"published"}
```

انتشار بدون `published_at`، زمان فعلی UTC را ثبت می‌کند. برای زمان‌بندی، وضعیت را `published` و `published_at` را با تاریخ UTC آینده بفرستید. تا آن زمان محتوای زمان‌بندی‌شده در API عمومی دیده نمی‌شود.

## قرارداد داده و امنیت

- `title`: حداکثر 240 کاراکتر
- `summary`: حداکثر 1000 کاراکتر
- `body`: حداکثر 50,000 کاراکتر
- `image_url`: فقط HTTPS یا مسیر نسبی سایت مانند `/images/banner.webp`
- `image_alt`: حداکثر 300 کاراکتر
- `data`: JSON ساختاریافته با حداکثر 12KB و پنج سطح تو‌در‌تو
- `seo_title`: حداکثر 70 و `seo_description`: حداکثر 170 کاراکتر
- HTML خام در فیلدهای متنی رد می‌شود؛ از `v-html` برای نمایش body استفاده نکنید. متن را به‌صورت Text رندر کنید یا Markdown را با Sanitizer معتبر سمت فرانت پاک‌سازی کنید.
- URLهای `javascript:`، `http:` و URLهای پروتکل-نسبی رد می‌شوند.
- کلیدهای حساس مانند `password`, `refresh_token`, `access_token`, `secret`, `api_key` در `data` مجاز نیستند.
- حذف محتوا Soft Delete است؛ رکورد و تاریخچه حذف فیزیکی نمی‌شوند. بازیابی به Draft برمی‌گردد و نیاز به انتشار دوباره دارد.
- هر Create/Update/Publish/Archive/Delete/Restore در `cms_content_revisions` ثبت می‌شود.
- محدودیت اندازه، Pagination و ACL سمت سرور اعمال می‌شود.

### فایل تصویر

این نسخه **آپلود فایل باینری** ایجاد نمی‌کند؛ چون در تنظیمات فعلی Backend هیچ سرویس Object Storage یا Bucket تأییدشده‌ای برای CMS ثبت نشده است. مدیر می‌تواند URL امن تصویر یا مسیر asset موجود را ثبت کند. برای آپلود مستقیم باید Storage مقصد (مثلاً فضای Object Storage موجود) و سیاست دسترسی/حجم/نوع فایل جداگانه مشخص شود؛ فایل به‌صورت Base64 داخل PostgreSQL ذخیره نمی‌شود.

## اتصال Nuxt/Nitro

مرورگر نباید مستقیم به Vercel Backend یا JWT دسترسی داشته باشد. مسیرهای BFF اضافه‌شده:

- `/api/mp/content` و `/api/mp/content/{type}/{slug}`
- `/api/mp/admin/content`
- `/api/mp/admin/content/{id}`
- `/api/mp/admin/content/{id}/revisions`
- `/api/mp/admin/content/{id}/restore`

در درخواست‌های مدیریت، Nitro کوکی HttpOnly را به Authorization سرور-به-سرور تبدیل می‌کند؛ FastAPI همچنان `admin_identity` را enforce می‌کند. تنظیم `Origin` برای POST/PATCH/DELETE نیز در BFF الزامی است.

## Migration و انتشار

Migration افزایشی `20261115_03` فقط دو جدول `cms_content` و `cms_content_revisions` و ایندکس‌های آن‌ها را اضافه می‌کند. جدول‌های `auth_*`, `courses`, `course_sessions`, `course_registrations` و `staff_access` تغییر یا حذف نمی‌شوند.

پیش از اعمال Migration روی دیتابیس Staging:
1. Backup/Snapshot از Neon Staging تأیید شود.
2. Migration روی شاخه موقت Neon اجرا و جدول‌ها/Constraints بررسی شوند.
3. تست‌های Alembic upgrade/downgrade و Unit Tests موفق باشند.
4. Migration فقط روی Staging اعمال شود؛ دیتابیس Production جداگانه نیازمند برنامه انتشار و تأیید است.

## نکته هماهنگی با Frontend

مخزن Frontend Nuxt در دسترس این تغییر نبود. کد Nitro و قراردادها در همین مخزن Backend برای تحویل به همکار اضافه شده‌اند؛ همکار باید ساختار صفحات فعلی را بررسی کند و فقط بخش‌هایی را که واقعاً در سایت وجود دارند به این API متصل کند. مسیر یا صفحه‌ای به‌صورت فرضی به فرانت اضافه نشده است.
