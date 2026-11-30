# راهنمای نصب Backend منشور پلاس — CMD ویندوز

این مخزن فقط Backend با Python/FastAPI است و از Nuxt مستقل نگهداری می‌شود. کارهای زیر را در **CMD** انجام بده، نه PowerShell.

## ۱. دریافت سورس

مخزن Private باید با اکانتی که دسترسی دارد Clone شود:

```bat
git clone https://github.com/merajbasiri/manshoorplus-fastapi-backend.git
cd manshoorplus-fastapi-backend
```

اگر مخزن را با نام دیگری ساختی، آدرس را مطابق GitHub اصلاح کن.

## ۲. نصب

```bat
py -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements-dev.txt
if not exist .env copy .env.example .env
```

برای اجرای محلی، فایل `.env` را با یک `JWT_SECRET_KEY` امن تکمیل کن. این فرمان کلید تازه‌ای تولید می‌کند و آن را بدون نمایش در خروجی در `.env` ثبت می‌کند:

```bat
python -c "import secrets,pathlib; p=pathlib.Path('.env'); a=p.read_text(encoding='utf-8').splitlines() if p.exists() else []; a=[x for x in a if not x.startswith('JWT_SECRET_KEY=')]; a.append('JWT_SECRET_KEY='+secrets.token_urlsafe(48)); p.write_text('\n'.join(a)+'\n',encoding='utf-8'); print('JWT key saved')"
```

فایل `.env` را به GitHub نفرست و کلید محلی و محیط Production را یکی نکن.

## ۳. راه‌اندازی پایگاه‌داده محلی و تست

```bat
python -m alembic upgrade head
python -m pytest -q
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

سپس `http://127.0.0.1:8000/health` و `http://127.0.0.1:8000/docs` را باز کن. اگر سرور در حال اجرا است، پنجره CMD باید باز بماند.

## ۴. قرارداد ارتباط با فرانت‌اند

- `POST /auth/register` : JSON شامل `full_name`, `email`, `password`
- `POST /auth/login` : JSON شامل `email`, `password`
- `GET /auth/me` : هدر `Authorization: Bearer <access_token>`
- `POST /auth/refresh` : هدر `X-Refresh-Token: Bearer <refresh_token>`
- `POST /auth/logout` : هدر `X-Refresh-Token: Bearer <refresh_token>`

Access Token ۱۵ دقیقه اعتبار دارد و Refresh Token پیش‌فرض تا ۷ روز (از زمان ورود اولیه) معتبر است. Refresh Token با هر تمدید چرخش دارد و نسخه قبلی نامعتبر می‌شود. Nuxt بهتر است توکن‌ها را سمت سرور و داخل کوکی HttpOnly مدیریت کند و از ارسال آن‌ها به JavaScript مرورگر خودداری کند.

**توجه:** این طراحی در محیط Development با SQLite قابل تست است، اما برای Production نیازمند PostgreSQL، HTTPS، تنظیم امنیت کوکی‌ها، کنترل نرخ مبتنی بر IP و بررسی CSRF/Origin است. سرویس FastAPI باید فقط از مسیر پروکسی قابل‌اعتماد Nuxt در دسترس باشد.

## ۵. همکاری تیمی

- برای هر قابلیت/اصلاح یک Branch جداگانه بسازید، مثلاً `feature/password-reset`.
- تغییرات را در Pull Request ثبت کنید و پیش از ادغام، تست‌ها را اجرا کنید.
- هیچ اطلاعات واقعی کاربر یا Secret در Issue، Log، Commit و Pull Request قرار ندهید.
- تغییرات Breaking در API را پیش از Merge به تیم Frontend اطلاع دهید.
