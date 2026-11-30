# راهنمای Vercel برای Backend منشور پلاس

> این فایل صرفاً برای آماده‌سازی و تحویل Backend است. هنوز روی Vercel Deploy نشده است و **نباید بدون آزمایش و مجوز تجاری به Production متصل شود**.

## معماری فعلی

- Backend: Python 3.12 + FastAPI (Vercel Functions)
- Database: **Neon PostgreSQL** اختصاصی پروژه احراز هویت، منطقه Frankfurt
- Frontend: Nuxt در مخزن جداگانه؛ درخواست‌های حساس فقط از طریق سرور Nuxt (BFF/Nitro)
- Source: `merajbasiri/manshoorplus-fastapi-backend`
- Branch آزمایشی: `deploy/vercel-fastapi-staging`

در ریشه مخزن، `index.py` متغیر ASGI `app` را از `app.main` صادر می‌کند و `.python-version` نسخه 3.12 را مشخص می‌کند. مطابق راهنمای رسمی جدید Vercel، برای FastAPI **vercel.json اجباری نیست**.

## نکته جدی درباره پلن

استفاده از Vercel Hobby به استفاده **شخصی و غیرتجاری** محدود شده است. همچنین همکاری تیمی روی مخازن Private در Hobby پشتیبانی نمی‌شود؛ برای ارائه دسترسی داشبورد/Deploy به همکار، باید یک Team با پلن مناسب داشته باشید. از اشتراک‌گذاری حساب/رمز Vercel خودداری کنید.

- https://vercel.com/docs/frameworks/backend/fastapi
- https://vercel.com/docs/deployments/troubleshoot-project-collaboration
- https://vercel.com/docs/limits/fair-use-guidelines

## راه‌اندازی ایمن محیط مجزا

۱. با Plan مجاز، یک Project مستقل از GitHub repo ایجاد کنید، Root Directory را در ریشه Backend بگذارید، Framework Preset را FastAPI انتخاب کنید و Production Branch را پس از بازبینی تعیین کنید.

۲. **ابتدا Environment Variables را به‌صورت Secret در Preview** تعریف کنید؛ هیچ Secret در Git یا فایل قابل دریافت از کاربر قرار ندهید:

| Key | مقدار |
|---|---|
| `ENVIRONMENT` | `production` |
| `DATABASE_URL` | اتصال SSL به Neon Staging، با prefix `postgresql+psycopg://` |
| `JWT_SECRET_KEY` | کلید تصادفی جدید و ثابت، حداقل ۳۲ کاراکتر |
| `JWT_ISSUER` | `manshoorplus-auth` |
| `JWT_AUDIENCE` | `manshoorplus-nuxt` |
| `SESSION_LIFETIME_DAYS` | `7` |

۳. **Migration باید یک بار، به صورت جداگانه** روی DB خالی Staging اجرا شود (نه هنگام شروع هر Vercel Function). با استفاده از محیط ایزوله و URL محرمانه:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m alembic upgrade head
```

این migration فقط روی PostgreSQL اختصاصی Staging اجرا شود. قبل از دستور سوم، `DATABASE_URL` درست را از Secret manager به محیط همان اجرای محلی بدهید. هرگز Migration روی دیتابیس آکادمی یا Production اجرا نکنید.

۴. منطقه Functions را تا حد ممکن نزدیک Neon در Frankfurt قرار دهید و Deployment آزمایشی را اجرا کنید. ابتدا `/health`، سپس Register → Login → Me → Refresh → Logout را با Postman روی داده آزمایشی بررسی کنید.

۵. **نکات امنیتی قبل از اتصال به کاربران واقعی**: Rate Limit مبتنی بر IP و جلوگیری از Abuse در Register/Login، بازبینی CSRF/Origin و BFF، نظارت خطا، هماهنگی Refresh بین چند instance، اتصال پایدار DB و برنامه backup/rollback.

## قرارداد درخواست‌ها

```http
GET /health

POST /auth/register
Content-Type: application/json

POST /auth/login
Content-Type: application/json

GET /auth/me
Authorization: Bearer <access_token>

POST /auth/refresh
X-Refresh-Token: Bearer <refresh_token>

POST /auth/logout
X-Refresh-Token: Bearer <refresh_token>
```

Access Token پانزده دقیقه معتبر است و Refresh Token در هر بار تمدید Rotate می‌شود. دریافت و نگهداری Token از طریق BFF Nuxt با HttpOnly cookie انجام شود، نه LocalStorage مرورگر.

## همکاری با همکار

- در GitHub، همکار به Repository خصوصی با حداقل سطح دسترسی موردنیاز افزوده شود، روی Branch کار کند و Pull Request باز کند.
- دسترسی مشترک Vercel برای Private repository فقط با قابلیت Team collaboration متناسب با پلن انجام شود.
- به‌جای اشتراک رمز حساب، Secrets یا کلید JWT، از RBAC و Environment Variables استفاده شود.

تا زمان تأیید تجاری و امنیتی، از انتشار این API به عنوان Production سرویس واقعی منصور پلاس خودداری کنید.
