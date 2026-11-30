# مستندات API احراز هویت منشور پلاس — FastAPI v0.5.0

این سند با کدهای فعلی `app/main.py`، `app/schemas.py` و `app/security.py` منطبق است و فقط APIهای موجود را توضیح می‌دهد. این Backend در Production باید **خصوصی و پشت سرور Nuxt/Nitro** باشد.

## راه‌اندازی و دسترسی محلی

- **Base URL:** `http://127.0.0.1:8000`
- **Swagger:** `http://127.0.0.1:8000/docs` (در حالت Development)
- **OpenAPI:** `http://127.0.0.1:8000/openapi.json`
- درخواست‌های POST مربوط به ثبت‌نام و ورود دارای `Content-Type: application/json` هستند.

در Windows CMD، در ریشه مخزن Backend:

```bat
py -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements-dev.txt
if not exist .env copy .env.example .env
rem JWT_SECRET_KEY قوی و منحصربه‌فرد را به .env اضافه کنید
python -m alembic upgrade head
python -m pytest -q
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

راهنمای مفصل: [SETUP-WINDOWS-CMD-FA.md](../SETUP-WINDOWS-CMD-FA.md).

## قرارداد توکن‌ها

| مورد | رفتار پیاده‌سازی‌شده |
|---|---|
| JWT algorithm | HS256 |
| Access Token | **۱۵ دقیقه (۹۰۰ ثانیه)** |
| Refresh Token | اعتبار تا پایان نشست اولیه؛ پیش‌فرض **۷ روز** (قابل تنظیم با `SESSION_LIFETIME_DAYS`) |
| Header دسترسی | `Authorization: Bearer <ACCESS_JWT>` |
| Header تمدید و خروج | `X-Refresh-Token: Bearer <REFRESH_JWT>` |
| Refresh Rotation | با هر Refresh موفق یک جفت توکن جدید صادر می‌شود و Refresh قبلی دیگر قابل استفاده نیست |
| پاسخ Login/Register/Refresh | توکن‌ها در **JSON response body** هستند؛ در فراخوانی‌های بعدی از طریق **Header** ارسال می‌شوند |

**توجه:** «۱۵ دقیقه» زمان انقضای Access JWT است، نه زمان انقضای Refresh JWT. FastAPI خودش Refresh را هر ۱۵ دقیقه اجرا نمی‌کند؛ سرور Nuxt/Nitro باید پیش از انقضا (مثلاً دقیقه ۱۴) آن را تمدید کند. در Postman تمدید به‌صورت دستی انجام می‌شود.

## API Endpoints

### 1. GET /health

بدون احراز هویت. **200 OK**

```json
{"status":"ok"}
```

### 2. POST /auth/register

**بدون توکن**؛ ایجاد کاربر و صدور JWT. **201 Created**

```json
{
  "full_name": "کاربر آزمایشی",
  "email": "tester@example.com",
  "password": "ExampleOnly123!"
}
```

- `full_name`: ۲ تا ۱۰۰ کاراکتر، حذف فاصله‌های تکراری
- `email`: ایمیل معتبر؛ ذخیره به صورت lowercase
- `password`: ۸ تا ۱۲۸ کاراکتر
- **409** برای ایمیل تکراری، **422** برای ورودی نامعتبر

نمونه *ساختاری* پاسخ (مقادیر زیر واقعی نیستند):

```json
{
  "user": {
    "id": "00000000-0000-0000-0000-000000000001",
    "full_name": "کاربر آزمایشی",
    "email": "tester@example.com",
    "created_at": "2026-11-07T12:00:00"
  },
  "token_type": "bearer",
  "access_token": "<ACCESS_JWT>",
  "refresh_token": "<REFRESH_JWT>",
  "expires_in": 900
}
```

### 3. POST /auth/login

**بدون توکن**؛ پاسخ موفق **200 OK** با همان ساختار `AuthResponse`.

```json
{"email":"tester@example.com","password":"ExampleOnly123!"}
```

- **401** ایمیل یا رمز اشتباه
- **429** پس از پنج تلاش ناموفق ثبت‌شده برای یک ایمیل در پنجره ۱۵ دقیقه‌ای
- **422** ورودی نامعتبر
- محدودسازی فعلی بر پایه هش ایمیل است و به‌تنهایی جایگزین Rate Limiting مبتنی بر IP در Production نیست.

### 4. GET /auth/me

درخواست با Access Token:

```http
GET /auth/me
Authorization: Bearer <ACCESS_JWT>
```

**200 OK**؛ اطلاعات کاربر شامل `id`، `full_name`، `email` و `created_at` (بدون رمز). **401** اگر توکن نباشد، معتبر نباشد، منقضی شده باشد، نوعش اشتباه باشد یا نشست باطل شده باشد.

### 5. POST /auth/refresh

بدون Body:

```http
POST /auth/refresh
X-Refresh-Token: Bearer <CURRENT_REFRESH_JWT>
```

**200 OK** با `AuthResponse` و هر دو توکن **جدید**. برای درخواست بعدی فقط آخرین Refresh JWT معتبر است؛ ارسال Refresh قبلی **401** خواهد داد. رقابت هم‌زمان Refresh ممکن است **409** ایجاد کند.

### 6. POST /auth/logout

بدون Body:

```http
POST /auth/logout
X-Refresh-Token: Bearer <LATEST_REFRESH_JWT>
```

**204 No Content** و نشست مربوطه ابطال می‌شود؛ Access Token متعلق به نشست نیز دیگر برای `/auth/me` پذیرفته نیست. هدر مفقود یا JWT نامعتبر **401** خواهد داد. برای خروج، آخرین Refresh Token را بفرستید.

## Postman — راهنمای کار تیمی

فایل‌ها:

- [Collection](../postman/ManshoorPlus-Auth.postman_collection.json)
- [Environment خالی و امن](../postman/ManshoorPlus-Local.postman_environment.json)

۱. هر دو JSON را در Postman از **Import** وارد کنید.  
۲. Environment با نام **Manshoor Plus — Local (Template)** را انتخاب کنید.  
۳. در متغیرهای محلی Postman مقادیر `user_email` (ایمیل تست جدید)، `user_password` (رمز تست قوی) و در صورت نیاز `full_name` را تنظیم کنید.  
۴. Backend محلی را اجرا کنید. سپس درخواست‌ها را به ترتیب **Health → Register → Login → My Profile → Rotate Refresh Token → Logout** اجرا کنید.  
۵. اسکریپت‌های `Tests` بعد از درخواست موفق، `access_token` و `refresh_token` را در Environment فعال ذخیره می‌کنند؛ با Refresh آن‌ها را جایگزین و با Logout پاک می‌کنند. اگر Register با ایمیل تکراری **409** داد، ایمیل تست جدید انتخاب کنید.

**هشدار:** اگر Environment حاوی JWT و رمز را Export، Sync یا Share کنید، امکان افشای Secrets وجود دارد. فقط فایل Template خالی را در Git نگه دارید؛ هر نفر داده‌های آزمایشی و توکن‌های خود را به‌صورت خصوصی مدیریت کند.

## خطاهای کلیدی و ملاحظات Production

| HTTP | معنی |
|---|---|
| 200/201/204 | موفق، بسته به Endpoint |
| 401 | احراز هویت ناموفق یا توکن نامعتبر/منقضی |
| 409 | ایمیل تکراری یا تداخل تمدید توکن |
| 422 | خطای اعتبارسنجی ورودی |
| 429 | محدودشدن تلاش Login |

- برای **Production** به PostgreSQL، HTTPS، مدیریت امن Secrets، بررسی CSRF/Origin و Rate Limiting مبتنی بر IP نیاز داریم.
- سمت مرورگر نباید Refresh JWT را از طریق JavaScript در دسترس بگذارد. لایه سرور Nuxt مسئول نگهداری کوکی HttpOnly و ارسال Headerها به FastAPI است.
- هماهنگی Refresh در اجرای چند Instance یک موضوع مستقل است و قبل از Deploy باید حل و تست شود.
- این مستندات و کالکشن تغییری در Backend، دیتابیس یا Deployment ایجاد نمی‌کنند.


## افزوده‌های نسخه v0.4 — مدیریت نشست و اتصال Nuxt/Nitro

این نسخه **APIهای قبلی /auth و /api/v1 را حفظ می‌کند** و سه Endpoint افزایشی ارائه می‌دهد:

- `GET /auth/sessions` با `Authorization: Bearer <ACCESS_JWT>`: فهرست نشست‌های فعالِ فقط همان کاربر، شامل `id`, `created_at`, `expires_at`, `current`. هش Refresh Token یا داده محرمانه نمایش داده نمی‌شود.
- `DELETE /auth/sessions/{session_id}` با هدر Access: ابطال یک نشست **متعلق به همین کاربر**، پاسخ `204`؛ شناسه ناموجود یا متعلق به کاربر دیگر `404` دارد.
- `POST /auth/logout-all` با Access: ابطال تمام نشست‌های همین کاربر و تمام Access/Refresh JWTهای مربوطه، پاسخ `204`.

برای اتصال واقعی Frontend، کد و راهنمای تحویل Nitro را ببینید:
[`integrations/nuxt4/README-FA.md`](../integrations/nuxt4/README-FA.md).

**مرز مسئولیت:** FastAPI توکن‌ها را در JSON صادر می‌کند؛ فقط Nitro با فراخوانی سرور به سرور پاسخ را می‌گیرد و کوکی HttpOnly روی **دامنه خود فرانت‌اند** می‌سازد. FastAPI هیچ کوکی مربوط به دامنه فرانت‌اند صادر نمی‌کند و JWT به کلاینت Javascript یا SSR Payload نباید داده شود.

هرگونه تنظیم Cookie، Origin/CSRF، Refresh خودکار و مدیریت Loading/Error روی Nuxt/Nitro پیاده‌سازی و در Frontend واقعی تست می‌شود. قبل از Production، وضعیت چند Worker/Tab برای Refresh Rotation بررسی شود.


## CMS (v1)

مستندات API مدیریت محتوای سایت (معرفی مجموعه، بنرها، FAQ، مقالات و مدرسان) در فایل [CMS-API-FA.md](CMS-API-FA.md) آمده است. این ماژول به‌صورت افزایشی اضافه شده و جدول‌های Auth و Course را تغییر نمی‌دهد.
