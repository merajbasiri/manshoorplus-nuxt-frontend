# API دوره‌ها و درخواست ثبت‌نام — منشور پلاس (v0.3)

این فایل از قرارداد ارسالی توسعه یافته و مطابق پیاده‌سازی FastAPI در شاخه `feat/course-registration-staging-v1` است.

## Base URL

```
https://manshoorplus-auth-staging.vercel.app/api/v1
```

- فرمت: JSON؛ خطای مسیرهای جدید: `{"error":{"code":"...","message":"...","fields":{}}}`
- ذخیره موبایل: `09xxxxxxxxx`؛ ارقام فارسی و عربی به لاتین تبدیل می‌شوند.
- `mode`: `online` یا `in_person`
- `level`: `beginner`، `intermediate`، `advanced`
- وضعیت درخواست: `new`، `contacted`، `interested`، `paid`، `no_answer`، `not_interested`، `cancelled`
- Access Token JWT همچنان ۱۵ دقیقه معتبر است. برای پنل: `Authorization: Bearer <access_token>`.

## درخواست‌های عمومی

| متد | مسیر | توضیح |
| --- | --- | --- |
| GET | `/courses` | `mode`, `level`, `q`, `page`, `page_size`؛ فقط دوره‌های فعال |
| GET | `/courses/{slug}` | جزئیات، سرفصل‌ها، پیش‌نیازها و مدرسان |
| GET | `/courses/{slug}/sessions` | فیلتر `mode`, `city`؛ فقط نوبت‌های باز و دارای ظرفیت |
| POST | `/registrations` | ثبت درخواست تماس پشتیبانی؛ بدون پرداخت |
| POST | `/otp/request` و `/otp/verify` | فعلاً **501**: SMS provider پیکربندی نشده؛ کد جعلی صادر نمی‌شود |

### نمونه ثبت درخواست

```http
POST /api/v1/registrations
Content-Type: application/json
Idempotency-Key: request-unique-id-from-client
```

```json
{
  "full_name": "هنرجوی آزمایشی",
  "phone": "09123456789",
  "course_id": "UUID دوره موجود",
  "session_id": null,
  "preferred_mode": "online",
  "city": null,
  "message": "برای اطلاع از زمان شروع تماس بگیرید",
  "consent": true,
  "utm": {"source": "website", "medium": "organic", "campaign": null}
}
```

پاسخ `201` شامل `id`, `status: new` و `message` است. اگر `Idempotency-Key` تکرار شود و محتوای درخواست یکسان باشد، همان شناسه بازمی‌گردد. اگر کلید با بدنه متفاوت تکرار شود، `409` است. ثبت مجدد همان شماره و دوره طی ۱۰ دقیقه بدون کلید `409` می‌دهد.

خطاهای مهم: `400` رضایت ناقص یا سشن نامطابق، `404` دوره ناموجود، `409` تکرار، `422` ورودی نامعتبر/ظرفیت تکمیل، `429` نرخ درخواست زیاد.

## احراز هویت پنل

| متد | مسیر | بدنه/هدر | نتیجه |
| --- | --- | --- | --- |
| POST | `/admin/auth/login` | `{"email":"...","password":"..."}` | `access_token`, `refresh_token`, `user.role` |
| POST | `/admin/auth/refresh` | `{"refresh_token":"..."}` | جفت توکن جدید به دلیل Rotation |
| POST | `/admin/auth/logout` | `X-Refresh-Token: Bearer ...` | 204 |
| GET | `/admin/auth/me` | `Authorization: Bearer ...` | نام، ایمیل، شناسه و نقش |

**امنیت:** ثبت‌نام عادی در `/auth/register` به هیچ عنوان دسترسی پنل اعطا نمی‌کند. رکورد `staff_access` باید از قبل توسط مدیر مجاز وجود داشته باشد.

### اعطای دسترسی اولیه مدیر (عملیات دستی با تأیید مالک)

هیچ Endpoint عمومی برای ساختن اولین Admin وجود ندارد. ابتدا حساب کاربری موردنظر باید از مسیر عادی ثبت شده باشد و مالک هویت او را تأیید کند. سپس فقط در **Neon Staging** از SQL پارامتری یا کنسول امن استفاده شود:

```sql
INSERT INTO staff_access (user_id, role, is_active, created_at)
SELECT id, 'admin', TRUE, NOW()
FROM auth_users
WHERE email = :verified_admin_email
ON CONFLICT (user_id) DO NOTHING;
```

این SQL فقط نمونه قراردادی است؛ مقدار `:verified_admin_email` را با مکانیزم پارامتر بایند کنید؛ آن را با رمز/توکن در GitHub قرار ندهید. بدون اعطای اولیه، تمام Endpointهای مدیریتی عمداً قابل استفاده نیستند.

## مدیریت درخواست‌ها (support و admin)

| متد | مسیر | عملکرد |
| --- | --- | --- |
| GET | `/admin/registrations` | فیلترهای `status`, `course_id`, `mode`, `assigned_to` (`me`/`none`/id)، `from`, `to`, `q`، `sort`, صفحه‌بندی |
| GET | `/admin/registrations/{id}` | اطلاعات، تاریخچه، یادداشت و پرداخت |
| PATCH | `/admin/registrations/{id}` | تغییر وضعیت، پشتیبان، سشن، پیگیری بعدی |
| POST | `/admin/registrations/{id}/claim` | برداشتن اتمیک لید؛ اگر دیگری برداشت 409 |
| POST | `/admin/registrations/{id}/notes` | `note`, `call_result`, `next_follow_up_at` |
| GET | `/admin/registrations/{id}/notes` | مشاهده یادداشت‌های تماس |
| POST | `/admin/registrations/{id}/convert` | `session_id`, `amount`, `payment_method`؛ ثبت فروش دستی و کسر اتمیک ظرفیت |
| DELETE | `/admin/registrations/{id}` | فقط admin؛ **حذف نرم** |
| GET | `/admin/registrations/export` | فقط admin؛ CSV با جلوگیری از Formula Injection |
| GET | `/admin/registrations/stats` | آمار بر اساس وضعیت، دوره، UTM و نرخ تبدیل |

ثبت `paid` از مسیر Patch مجاز نیست و فقط با `convert` ممکن است. تغییر وضعیت فروش ثبت‌شده به وضعیت دیگر بدون مسیر برگشت وجه مسدود است. `convert` **تأیید درگاه پرداخت نیست**؛ ثبت دستی توسط پرسنل مجاز است. در پایان، وضعیت و ظرفیت با یک تراکنش DB ثبت می‌شوند.

## مدیریت دوره‌ها، نوبت‌ها و کارکنان (admin)

- دوره‌ها: `GET/POST /admin/courses`، `GET/PUT/DELETE /admin/courses/{id}`، `PATCH /admin/courses/{id}/status`
- نوبت‌ها: `GET/POST /admin/courses/{id}/sessions`، `PUT/DELETE /admin/sessions/{id}`، `PATCH /admin/sessions/{id}/status`
- کارکنان: `GET/POST /admin/staff`، `PATCH /admin/staff/{user_id}`

`POST /admin/staff` فقط به کاربری که از قبل حساب `auth_users` دارد دسترسی `support` یا `admin` می‌دهد. آخرین مدیر فعال قابل غیرفعال‌کردن نیست.

DELETE دوره و نوبت نیز **حذف نرم** است (فقط غیرفعال) تا سوابق و FKهای موجود از بین نروند.

## حفاظت داده و وضعیت انتشار

- JWTها در مرورگر باید در کوکی HttpOnly از طریق Nuxt/Nitro BFF نگهداری شوند؛ در localStorage ذخیره نشوند.
- مسیرهای Auth و مدیریت و ثبت‌نام با `Cache-Control: private, no-store` برمی‌گردند.
- شماره تماس فقط برای تیم پشتیبانی دارای JWT و دسترسی Staff قابل مشاهده است؛ دسترسی‌های خواندن و نوشتن در جدول `registration_audit` ثبت می‌شوند.
- Rate Limit اولیه در دیتابیس است؛ برای بار واقعی نیاز به WAF/IP Rate Limit در لبه، CAPTCHA مناسب و مانیتورینگ جداگانه داریم.
- پیامک OTP و اعلان Telegram/Email/SMS **عمداً غیرفعال‌اند** تا در نبود ارائه‌دهنده واقعی ادعای تأیید یا ارسال نداشته باشیم.
- مجموعه حاضر ابتدا برای **Staging** است. از پلن Hobby برای Production تجاری استفاده نشود.
- Schema Migration: `20261111_02`، افزایشی و بدون تغییر جدول‌های احراز هویت. Snapshot قبل از اعمال در Neon Staging تهیه شده است.


---

# کاتالوگ عمومی دوره‌ها — قرارداد جدید هم‌فرمت مقالات (v2)

برای اینکه فرانت‌اند دوره‌ها را با همان الگوی استاندارد مقالات دریافت کند، قرارداد جدید و افزایشی زیر اضافه شده است. این API از جدول‌های موجود `courses` و `course_sessions` استفاده می‌کند و **هیچ Migration یا تغییر Schema لازم ندارد**.

> **سازگاری:** مسیرهای قدیمی `/api/v1/courses` و `/api/v1/courses/{slug}` بدون تغییر باقی مانده‌اند. فرانت‌اند جدید باید از مسیرهای `/api/v2/courses` استفاده کند. بنابراین مصرف‌کننده‌های قبلی نمی‌شکنند.

## Base URL

```
https://manshoorplus-auth-staging.vercel.app/api/v2/courses
```

## Endpointهای عمومی

| Method | Endpoint | کاربرد |
|---|---|---|
| GET | `/api/v2/courses` | فهرست دوره‌ها با Pagination و فیلتر |
| GET | `/api/v2/courses/filters` | گزینه‌های فیلتر قابل استفاده |
| GET | `/api/v2/courses/{slug}` | جزئیات دوره، سرفصل‌ها، نوبت‌ها و دوره‌های مرتبط |
| GET | `/api/v2/courses/{slug}/sessions` | نوبت‌های باز یک دوره با فیلتر نوع برگزاری و شهر |

همه مسیرها عمومی و فقط خواندنی هستند؛ برای دریافت آن‌ها JWT لازم نیست.

## ۱. فهرست دوره‌ها و فیلترها

نمونه درخواست:

```http
GET /api/v2/courses?page=1&per_page=10&level=beginner&mode=online&sort=newest
Accept: application/json
```

Query Parameters:

| پارامتر | نوع | پیش‌فرض | توضیح |
|---|---|---|---|
| `page` | integer | 1 | شماره صفحه؛ حداقل 1 |
| `per_page` | integer | 10 | تعداد در صفحه؛ بازه 1 تا 100 |
| `search` | string | — | جست‌وجو در عنوان، خلاصه و slug؛ حداکثر 100 کاراکتر |
| `q` | string | — | نام جایگزین `search` برای سازگاری |
| `level` | enum | — | `beginner`، `intermediate` یا `advanced` |
| `mode` | enum | — | `online` یا `in_person`؛ فقط دوره دارای نوبت باز و ظرفیت |
| `city` | string | — | تطبیق دقیق شهر در نوبت‌های باز و دارای ظرفیت |
| `sort` | enum | `default` | `default`، `newest`، `oldest`، `title_asc`، `title_desc` |

تمام فیلترها **قبل از Pagination** در Query دیتابیس اعمال می‌شوند. اگر `mode` و `city` هم‌زمان فرستاده شوند، هر دو باید روی یک نوبت قابل ثبت‌نام منطبق باشند.

نمونه پاسخ `200 OK`:

```json
{
  "success": true,
  "message": "Courses retrieved successfully",
  "data": [
    {
      "id": "00000000-0000-4000-8000-000000000222",
      "title": "مهندسی پرامپت (نمونه آزمایشی)",
      "slug": "ai-prompt-engineering-demo",
      "excerpt": "آشنایی عملی با طراحی، ارزیابی و بهبود پرامپت برای ابزارهای هوش مصنوعی.",
      "status": "active",
      "level": "beginner",
      "duration_hours": 16,
      "available_modes": ["online"],
      "next_start_date": "2027-01-10",
      "starting_price": 4800000,
      "instructors": ["مدرس آزمایشی منشور پلاس"],
      "created_at": "2026-11-18T06:00:00Z"
    }
  ],
  "meta": {
    "current_page": 1,
    "per_page": 10,
    "total": 4,
    "total_pages": 1,
    "has_next": false,
    "has_prev": false
  },
  "links": {
    "self": "/api/v2/courses?page=1&per_page=10&level=beginner&mode=online&sort=newest",
    "first": "/api/v2/courses?page=1&per_page=10&level=beginner&mode=online&sort=newest",
    "prev": null,
    "next": null,
    "last": "/api/v2/courses?page=1&per_page=10&level=beginner&mode=online&sort=newest"
  }
}
```

نکات DTO:

- `excerpt` از `courses.summary` خوانده می‌شود.
- `status` برای دوره فعال عمومی مقدار `active` دارد.
- `available_modes`، `next_start_date` و `starting_price` از نوبت‌های فعال، باز و دارای ظرفیت محاسبه می‌شوند.
- `starting_price` کمترین قیمت نوبت‌های قابل ثبت‌نام است؛ مبلغ نمونه به‌تنهایی واحد پول را تعیین نمی‌کند.
- چون Schema فعلی Course فیلد تصویر، بازدید، نویسنده مستقل یا تاریخ انتشار ندارد، این فیلدها جعل یا از اطلاعات نامرتبط پر نمی‌شوند.
- شناسه‌ها UUID واقعی دیتابیس هستند؛ شناسه عددی ساختگی نداریم.

## ۲. گزینه‌های فیلتر

درخواست:

```http
GET /api/v2/courses/filters
```

نمونه پاسخ:

```json
{
  "success": true,
  "message": "Course filters retrieved successfully",
  "data": {
    "levels": [
      {"value": "beginner", "label": "مقدماتی"},
      {"value": "intermediate", "label": "متوسط"}
    ],
    "modes": [
      {"value": "in_person", "label": "حضوری"},
      {"value": "online", "label": "آنلاین"}
    ],
    "cities": [
      {"value": "تهران", "label": "تهران"}
    ],
    "sort_options": [
      {"value": "default", "label": "پیش‌فرض"},
      {"value": "newest", "label": "جدیدترین"},
      {"value": "oldest", "label": "قدیمی‌ترین"},
      {"value": "title_asc", "label": "عنوان: الف تا ی"},
      {"value": "title_desc", "label": "عنوان: ی تا الف"}
    ]
  }
}
```

این گزینه‌ها از دوره‌های فعال و نوبت‌های قابل ثبت‌نام ساخته می‌شوند؛ شهر یا نوع برگزاری که فقط در نوبت بسته، غیرفعال یا تکمیل‌ظرفیت وجود داشته باشد، در فیلتر عمومی نمایش داده نمی‌شود.

## ۳. جزئیات دوره

درخواست:

```http
GET /api/v2/courses/python-foundations-demo
```

نمونه پاسخ:

```json
{
  "success": true,
  "message": "Course retrieved successfully",
  "data": {
    "id": "00000000-0000-4000-8000-000000000223",
    "title": "مبانی برنامه‌نویسی Python (نمونه آزمایشی)",
    "slug": "python-foundations-demo",
    "excerpt": "شروع برنامه‌نویسی با Python از مفاهیم پایه تا حل مسئله و تمرین‌های عملی.",
    "status": "active",
    "level": "beginner",
    "duration_hours": 24,
    "available_modes": ["in_person", "online"],
    "next_start_date": "2027-01-15",
    "starting_price": 5900000,
    "instructors": ["مدرس آزمایشی Python"],
    "created_at": "2026-11-18T06:01:00Z",
    "description": "این دوره آزمایشی برای بررسی نمایش جزئیات، سرفصل‌ها و چند نوبت برگزاری در API دوره‌ها ثبت شده است.",
    "syllabus": [
      "مبانی برنامه‌نویسی و الگوریتم",
      "متغیرها و انواع داده",
      "شرط و حلقه",
      "توابع و ساختار داده",
      "حل مسئله و پروژه کوچک"
    ],
    "prerequisites": [],
    "sessions": [
      {
        "id": "00000000-0000-4000-8000-000000000323",
        "course_id": "00000000-0000-4000-8000-000000000223",
        "mode": "online",
        "city": null,
        "venue": null,
        "start_date": "2027-01-15",
        "schedule": "پنجشنبه‌ها، ساعت ۱۶:۰۰",
        "price": 5900000,
        "capacity": 10,
        "remaining_capacity": 10,
        "registration_open": true,
        "is_active": true
      }
    ],
    "related_courses": []
  }
}
```

در پاسخ واقعی، `sessions` شامل همه نوبت‌های فعال، باز و دارای ظرفیت است. `related_courses` حداکثر سه دوره فعال هم‌سطح را نشان می‌دهد؛ اگر دوره هم‌سطح دیگری نباشد، از دوره‌های فعال دیگر استفاده می‌شود. نمونه بالا صرفاً ساختار پاسخ را نشان می‌دهد و فهرست Related بر اساس داده واقعی دیتابیس ساخته خواهد شد.

## ۴. نوبت‌های یک دوره

```http
GET /api/v2/courses/python-foundations-demo/sessions?mode=in_person&city=تهران
```

نمونه پاسخ:

```json
{
  "success": true,
  "message": "Course sessions retrieved successfully",
  "data": [
    {
      "id": "00000000-0000-4000-8000-000000000324",
      "course_id": "00000000-0000-4000-8000-000000000223",
      "mode": "in_person",
      "city": "تهران",
      "venue": "منشور پلاس - تهران (نمونه آزمایشی)",
      "start_date": "2027-01-17",
      "schedule": "شنبه‌ها، ساعت ۱۷:۰۰",
      "price": 6900000,
      "capacity": 8,
      "remaining_capacity": 8,
      "registration_open": true,
      "is_active": true
    }
  ],
  "meta": {"total": 1}
}
```

## ۵. خطاها و اعتبارسنجی

پاسخ خطا برای مسیرهای v2 مانند APIهای جدید v1 استاندارد شده است:

```json
{
  "error": {
    "code": "course_not_found",
    "message": "دوره یافت نشد",
    "fields": {}
  }
}
```

| HTTP | حالت |
|---|---|
| 404 | دوره وجود ندارد یا غیرفعال است |
| 422 | صفحه، تعداد در صفحه، سطح، نوع برگزاری، شهر یا Sort نامعتبر |
| 200 با data خالی | هیچ دوره‌ای با فیلترهای معتبر پیدا نشده است |

## ۶. اتصال از Nuxt/Nitro

مرورگر باید از BFF هم‌دامنه فرانت‌اند استفاده کند؛ نه اینکه مستقیماً به آدرس FastAPI درخواست بزند.

| Method | مسیر Nuxt | مقصد FastAPI |
|---|---|---|
| GET | `/api/mp/v2/courses` | `/api/v2/courses` |
| GET | `/api/mp/v2/courses/filters` | `/api/v2/courses/filters` |
| GET | `/api/mp/v2/courses/{slug}` | `/api/v2/courses/{slug}` |
| GET | `/api/mp/v2/courses/{slug}/sessions` | `/api/v2/courses/{slug}/sessions` |

Composable آماده:
`integrations/nuxt4/app/composables/useCoursesApi.ts`

نمونه استفاده:

```typescript
const coursesApi = useCoursesApi()

const [filters, result] = await Promise.all([
  coursesApi.filters(),
  coursesApi.list({
    page: 1,
    per_page: 10,
    level: 'beginner',
    sort: 'newest',
  }),
])

const course = await coursesApi.detail('python-foundations-demo')
```

در UI، حالت‌های Loading، Error، Empty و Success باید جداگانه مدیریت شوند. فیلترهای جدید باید Query را تغییر دهند و صفحه را به 1 برگردانند.

## ۷. داده آزمایشی و سازگاری

- سه دوره آزمایشی جدید در Fixture با نام `fixtures/staging_demo_courses.json` تعریف شده‌اند؛ یک دوره تست قدیمی در Staging از قبل وجود داشته است.
- داده‌های نمونه باید فقط در Neon پروژه `manshoorplus-auth-staging` و Branch با نام `staging` درج شوند؛ نه در دیتابیس Production و نه در پروژه جداگانه `manshoorplus-academy`.
- Migration جدید لازم نیست؛ مدل‌ها و جدول‌های موجود `courses` و `course_sessions` استفاده می‌شوند.
- API قدیمی v1 حفظ شده است؛ تغییر فرمت پاسخ آن مجاز نیست تا زمانی که همه مصرف‌کننده‌های قدیمی مهاجرت کرده باشند.
- نمونه‌های دارای پسوند `-demo` و عنوان «نمونه آزمایشی» محتوای واقعی/پیشنهاد فروش قطعی نیستند و پس از پایان تست باید با تصمیم مالک از Staging پاک‌سازی شوند.


---

## تصویر و دسته‌بندی دوره‌ها — افزودهٔ سازگار با قبل (v2.1)

پیش از انتشار نسخه جدید، Migration افزایشی `20261119_04` فقط روی **Neon Staging** اجرا شود؛ دو ستون nullable به `courses` افزوده می‌شوند: `image_url VARCHAR(2048)` و `category VARCHAR(100)`. تمام دوره‌ها و ثبت‌نام‌های فعلی باقی می‌مانند. آکادمی و دیتابیس Production را تغییر ندهید.

فیلدهای جدید در `GET /api/v2/courses` و `GET /api/v2/courses/{slug}`:

```json
{
  "image": "https://cdn.example.com/courses/example.webp",
  "image_url": "https://cdn.example.com/courses/example.webp",
  "category": { "id": null, "name": "هوش مصنوعی", "slug": "هوش-مصنوعی" }
}
```

`image` نام کوتاه نمایشی و `image_url` نام ذخیره‌سازی است؛ هر دو یک URL را برمی‌گردانند. برای رکوردهای قدیمی بدون مقدار، هر سه فیلد `image`، `image_url` و `category` برابر `null` هستند. نمونه URL بالا **صرفاً قراردادی** است، نه تصویر آپلودشده یا موجودی واقعی.

`GET /api/v2/courses/filters` شامل `data.categories` پویا از دوره‌های فعال است:

```json
{
  "categories": [
    {
      "id": null,
      "name": "هوش مصنوعی",
      "slug": "هوش-مصنوعی",
      "value": "هوش مصنوعی",
      "label": "هوش مصنوعی"
    }
  ]
}
```

برای فیلتر، مقدار دقیق `value` را به Query Parameter `category` بدهید:

`GET /api/v2/courses?category=هوش%20مصنوعی&per_page=10`

فیلتر با `search`، `level`، `mode`، `city`، `sort` و Pagination ترکیب می‌شود و در `links` باقی می‌ماند. تعداد و گزینه‌های دسته‌بندی از داده واقعی `courses` خوانده می‌شود؛ دسته‌های دوره غیرفعال نمایش داده نمی‌شوند.

**ثبت/ویرایش در پنل:** `POST /api/v1/admin/courses` و `PUT /api/v1/admin/courses/{id}` دو ورودی اختیاری `image_url` و `category` می‌پذیرند. URL فقط HTTPS یا مسیر نسبی امن است؛ HTML و آدرس `javascript:` / `http:` رد می‌شوند. این افزوده **آپلود تصویر یا Storage** ایجاد نمی‌کند: فایل تصویر باید در CDN/Storage امن موجود باشد و URL آن از پنل ثبت شود. برای داده‌های موجود `image_url` یا `category` جعلی پر نمی‌شود.

**رابط Nuxt:** نوع‌های TypeScript و فیلتر در `integrations/nuxt4/app/composables/useCoursesApi.ts` به‌روزرسانی شده‌اند؛ در فرانت واقعی باید پس از بررسی مسیرهای فعلی ادغام شوند.

**ایمنی انتشار:** ابتدا از Neon Staging Snapshot/Branch بگیرید، Migration را اجرا و صحت ستون‌ها را بررسی کنید، سپس کد را روی Staging منتشر و تست‌های HTTP/Unit را انجام دهید. قبل از انتشار روی `manshoorplus.com`، تست واقعی Frontend و URL تصویر لازم است. Rollback امن در زمان وجود داده، بازگشت کد است؛ Downgrade ستون‌ها موجب حذف مقادیر جدید می‌شود.
