# نسخه اتصال فرانت‌اند واقعی منشور پلاس

منبع: فایل ZIP اصلی همکار؛ Nuxt 4 / Vue 3 / Nitro. پوشه backend قدیمی v0.2 از بسته انتشار کنار گذاشته شد (ZIP اصلی دست‌نخورده است). Backend مستقل موجود در Vercel/Neon جایگزین نشده است.

## تغییرات
- دوره‌های صفحه خانه و صفحه /courses از API واقعی خوانده می‌شوند؛ فیلتر دسته‌بندی و جستجو، صفحه‌بندی و جزئیات /courses/[slug].
- مقاله‌ها: /blog و /blog/[blog] با فیلتر دسته‌بندی و داده واقعی، متن به صورت escaped نمایش داده می‌شود (بدون v-html).
- دستیار دوره‌ها /chat به POST /api/v1/chatbot/ask متصل است. RAG مولد فعال نشده؛ حالت extractive فعلی نمایش داده می‌شود.
- Auth موجود با HttpOnly cookie و JWT حفظ شد. مقصد سروری authApiBase با متغیر محیطی تغییرپذیر است. حذف Secure cookie اصلاح شد.
- شهریه null اعلام نشده است، نه رایگان. تصاویر null با placeholder نمایش داده می‌شوند. داده ساختگی دوره‌ها در صفحه اصلی حذف شد.
- صفحات آزمایشی /test از نسخه انتشار کنار گذاشته شده‌اند و مسیرهایشان به خانه هدایت می‌شوند. لینک شبکه‌های اجتماعی آزمایشی غیرمرتبط حذف شده‌اند. فرم تماس هنوز API ندارد و ادعای ارسال موفق نمی‌کند.
- فرم ثبت‌نام دوره، پنل مدیریت و هماهنگی refresh چند instance هنوز کامل نشده‌اند. ثبت‌نام و ورود حساب کاربری از قبل در فایل وجود دارد. این نسخه فقط مناسب آزمایش Staging است؛ دیتابیس به‌هیچ‌وجه تغییر نکرده است.

## تست و اجرای ویندوز (PowerShell)
```powershell
node --version
npm ci
node --test tests/catalog-route.test.mjs
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm run build
npm run dev
```
Node 24.x پیشنهاد می‌شود. از کپی .env روی فایل موجود خودداری کنید. برای Staging هدر noindex,nofollow روی همه مسیرها تنظیم شده؛ فقط بعد از بررسی Production آن را حذف کنید. در محیط تولید NUXT_AUTH_COOKIE_SECURE=true باشد. در محیط HTTP محلی false.

## انتشار Preview روی Vercel بدون دست زدن به repo اشتباه
پوشه استخراج‌شده را در یک مخزن خصوصی جدا به نام manshoorplus-nuxt-frontend قرار دهید، یا در مخزن واقعی همکار پس از بررسی diff و هماهنگی او commit کنید. مخزن React موجود را overwrite نکنید. از Vercel Import کنید: Framework Nuxt، root پروژه، npm ci، npm run build، Output Directory پیش‌فرض Nuxt/Nitro (نه dist استاتیک)، Node 24.x. در Environment Variables:

NUXT_AUTH_API_BASE=https://manshoorplus-auth-staging.vercel.app
NUXT_AUTH_COOKIE_SECURE=true

روش بدون Git از PowerShell در پوشه استخراج‌شده پس از تست build:
```powershell
npx vercel login
npx vercel deploy
```
پروژه جدید جداگانه را انتخاب کنید؛ به پروژه React یا Backend لینک نکنید. فقط Preview، بدون --prod و بدون اتصال دامنه اصلی. متغیرها را در تنظیمات پروژه Preview ثبت و Redeploy کنید. لینک Preview را بررسی کنید.

## بررسی قبل از Production
- build/typecheck واقعی روی محیط دارای اینترنت؛ تست مرورگر موبایل و دسکتاپ، JWT login/register/me/logout و refresh روی چند instance، فیلتر و جزئیات دوره/مقاله، چت؛ بررسی CSRF/rate-limit و dependency audit.
- Backend Staging است، داده آزمایشی دارد. قبل از انتشار دامنه اصلی دیتابیس Production، داده، فرم ثبت‌نام دوره، اطلاعات تماس، عکس‌ها و مانیتورینگ باید تکمیل شوند.
- اجرای npm در محیط سازنده با EAI_AGAIN شکست خورد؛ فایل build نهایی یا Deploy آنلاین ساخته نشده است. ۷ تست مستقل Node پاس شدند؛ این تست‌ها جایگزین Build یا E2E نیستند. فایل .github/workflows/qa.yml برای CI در مخزن جدید اضافه شده است.
