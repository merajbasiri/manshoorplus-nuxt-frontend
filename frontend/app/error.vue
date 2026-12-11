<script setup lang="ts">
import type { NuxtError } from '#app'

/**
 * صفحهٔ خطای سراسری (Nuxt `error.vue`).
 *
 * محتوای صفحه از کد وضعیت خطا ساخته می‌شود: هر کد نگاشت اختصاصی خودش را
 * (تیتر فارسی، توضیح راهنما و آیکون) در `ERROR_CONTENT` دارد و کدهای ناشناخته
 * بر اساس خانوادهٔ ۴xx / ۵xx و پیام سرور، متن جایگزین می‌گیرند.
 *
 * قواعد پروژه:
 *  • همهٔ رنگ‌ها از توکن‌های معنایی `--ui-*` می‌آیند (تم روشن/تاریک خودکار).
 *  • فاصله‌ها روی شبکهٔ Tailwind و تایپوگرافی روی مقیاس `--text-*`.
 *  • دکمه‌ها از تم مرکزی (`app/app.config.ts`) استایل می‌گیرند.
 *  • «تلاش دوباره» فقط برای خطاهای گذرا (۴۰۸، ۴۲۹ و ۵xx) نمایش داده می‌شود؛
 *    برای ۴۰۴ یا ۴۰۳ تکرار همان درخواست بی‌فایده است.
 *
 * این صفحه مستقل از `NuxtLayout` رندر می‌شود تا اگر خطا از خود هدر/فوتر آمده
 * باشد، صفحهٔ خطا دوباره در همان چیدمان نیفتد (سربرگ برند و دکمهٔ خانه، مسیر
 * بازگشت را می‌دهند).
 */

interface ErrorContent {
  /** تیتر فارسی کد */
  title: string
  /** توضیح کوتاه و راهنمای اقدام */
  description: string
  /** آیکون Lucide متناسب با معنا */
  icon: string
}

/** نگاشت کدهای رایج HTTP به متن فارسی. */
const ERROR_CONTENT: Record<number, ErrorContent> = {
  400: {
    title: 'درخواست نامعتبر',
    description:
      'اطلاعات ارسال‌شده کامل یا معتبر نبود. یک‌بار دیگر تلاش کن یا به صفحهٔ اصلی برگرد.',
    icon: 'i-lucide-circle-alert',
  },
  401: {
    title: 'ورود لازم است',
    description:
      'برای دیدن این صفحه باید ابتدا وارد حساب کاربری‌ات شوی.',
    icon: 'i-lucide-lock-keyhole',
  },
  403: {
    title: 'دسترسی مجاز نیست',
    description:
      'حساب کاربری تو اجازهٔ دیدن این صفحه را ندارد. اگر فکر می‌کنی اشتباهی رخ داده، با پشتیبانی تماس بگیر.',
    icon: 'i-lucide-shield-ban',
  },
  404: {
    title: 'صفحه پیدا نشد',
    description:
      'آدرسی که دنبالش هستی وجود ندارد یا جابه‌جا شده است. می‌توانی از صفحهٔ اصلی ادامه بدهی.',
    icon: 'i-lucide-compass',
  },
  405: {
    title: 'روش درخواست پشتیبانی نمی‌شود',
    description:
      'این عملیات از طریق چنین درخواستی امکان‌پذیر نیست.',
    icon: 'i-lucide-ban',
  },
  408: {
    title: 'زمان درخواست تمام شد',
    description:
      'درخواست دیرتر از حد مجاز به سرور رسید؛ اتصال اینترنت را بررسی و دوباره تلاش کن.',
    icon: 'i-lucide-timer-off',
  },
  409: {
    title: 'تضاد در اطلاعات',
    description:
      'تغییری که خواستی با وضعیت فعلی هم‌خوانی ندارد. صفحه را دوباره بارگذاری کن و از نو تلاش کن.',
    icon: 'i-lucide-file-warning',
  },
  422: {
    title: 'اطلاعات نامعتبر',
    description:
      'بعضی فیلدها مقدار معتبری ندارند؛ آن‌ها را اصلاح کن و دوباره ارسال کن.',
    icon: 'i-lucide-file-warning',
  },
  429: {
    title: 'درخواست‌های بیش از حد',
    description:
      'کمی آرام‌تر! تعداد درخواست‌ها از حد مجاز گذشته است؛ چند لحظه صبر کن و دوباره تلاش کن.',
    icon: 'i-lucide-gauge',
  },
  500: {
    title: 'خطای سرور',
    description:
      'مشکلی در سمت ما پیش آمد و تیم فنی در جریان است. کمی بعد دوباره تلاش کن.',
    icon: 'i-lucide-server-crash',
  },
  502: {
    title: 'پاسخ نامعتبر از سرور',
    description:
      'سرویس مقصد پاسخ درستی برنگرداند. دوباره تلاش کن؛ اگر ادامه داشت به ما اطلاع بده.',
    icon: 'i-lucide-plug-zap',
  },
  503: {
    title: 'سرویس موقتاً در دسترس نیست',
    description:
      'در حال به‌روزرسانی یا نگهداری هستیم؛ چند دقیقهٔ دیگر برگرد.',
    icon: 'i-lucide-cloud-off',
  },
  504: {
    title: 'زمان پاسخ سرور تمام شد',
    description:
      'پاسخ در زمان مجاز دریافت نشد. اتصال را بررسی و دوباره تلاش کن.',
    icon: 'i-lucide-hourglass',
  },
}

/** خطاهای گذرا که تکرار درخواست برایشان معنا دارد. */
const RETRYABLE_CODES = new Set([408, 429])

const props = defineProps<{ error: NuxtError }>()

const route = useRoute()

/**
 * Nuxt 4.6 کد را در `status` می‌فرستد و `statusCode` را برای سازگاری عقب‌رو
 * نگه می‌دارد؛ هر دو پشتیبانی می‌شوند.
 */
const statusCode = computed(() => props.error.status ?? props.error.statusCode ?? 500)

const statusText = computed(
  () => props.error.statusText ?? props.error.statusMessage ?? '',
)

/** متن و آیکون نهایی: نگاشت کد، وگرنه متن جایگزین بر اساس خانوادهٔ کد. */
const content = computed<ErrorContent>(() => {
  const code = statusCode.value
  const mapped = ERROR_CONTENT[code]
  if (mapped) return mapped

  if (code >= 500) {
    return {
      title: 'خطای سرور',
      description:
        'مشکلی سمت سرور پیش آمد. کمی بعد دوباره تلاش کن؛ اگر ادامه داشت به ما اطلاع بده.',
      icon: 'i-lucide-server-crash',
    }
  }

  if (code >= 400) {
    return {
      title: 'درخواست نامعتبر',
      description:
        'این درخواست قابل پردازش نبود. یک‌بار دیگر تلاش کن یا به صفحهٔ اصلی برگرد.',
      icon: 'i-lucide-circle-alert',
    }
  }

  return {
    title: 'خطای نامشخص',
    description:
      'چیزی درست پیش نرفت. صفحه را دوباره بارگذاری کن؛ اگر مشکل ادامه داشت به ما اطلاع بده.',
    icon: 'i-lucide-triangle-alert',
  }
})

const canRetry = computed(
  () => RETRYABLE_CODES.has(statusCode.value) || statusCode.value >= 500,
)

/** جزئیات فنی — فقط در محیط توسعه و فقط وقتی پیامی وجود دارد. */
const technicalDetails = computed(() =>
  [statusText.value, props.error.message, props.error.stack]
    .filter(Boolean)
    .filter((part, index, parts) => parts.indexOf(part) === index)
    .join('\n\n'),
)

/** `import.meta.dev` فقط در اسکریپت خوانده می‌شود، نه در تمپلیت. */
const isDev = import.meta.dev

useHead({
  title: () => `${statusCode.value} — ${content.value.title}`,
  meta: [{ name: 'robots', content: 'noindex, nofollow' }],
})

function goHome() {
  clearError({ redirect: '/' })
}

function retry() {
  // مسیر فعلی را دوباره امتحان می‌کند (خطاهای گذرا).
  clearError({ redirect: route.fullPath || '/' })
}
</script>

<template>
  <main
    dir="rtl"
    aria-labelledby="error-title"
    class="relative isolate flex min-h-dvh flex-col items-center justify-center overflow-hidden bg-default px-4 py-16 text-center sm:px-6 lg:px-8"
  >
    <!-- ── پس‌زمینهٔ تزئینی (بدون تأثیر روی چیدمان) ───────────────── -->
    <div aria-hidden="true" class="pointer-events-none absolute inset-0 -z-10">
      <div
        class="absolute -top-40 start-[-15%] size-136 rounded-full bg-primary/10 blur-3xl"
      />
      <div
        class="absolute -bottom-48 end-[-15%] size-120 rounded-full bg-secondary/10 blur-3xl"
      />
    </div>

    <!-- ── برند: مسیر بازگشت همیشه در دسترس ───────────────────────── -->
    <NuxtLink
      to="/"
      class="mb-10 inline-flex items-center gap-2 rounded-sm focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-primary"
      @click.prevent="goHome"
    >
      <img src="/images/logo.png" alt="" aria-hidden="true" class="h-10 w-auto">
      <span class="text-lg font-extrabold tracking-tight">
        <span class="text-primary">منشور</span>
        <span class="text-secondary"> پلاس</span>
      </span>
    </NuxtLink>

    <!-- ── کد وضعیت + آیکون + توضیح متناسب با همان کد ─────────────── -->
    <span
      aria-hidden="true"
      class="grid size-16 place-items-center rounded-2xl bg-elevated text-primary shadow-(--app-shadow-card) ring-1 ring-default/60"
    >
      <UIcon :name="content.icon" class="size-8" />
    </span>

    <p class="mt-6 text-6xl font-black leading-none tracking-tight text-primary sm:text-8xl">
      {{ statusCode }}
    </p>

    <h1
      id="error-title"
      class="mt-4 text-2xl font-extrabold leading-tight text-highlighted sm:text-3xl"
    >
      {{ content.title }}
    </h1>

    <p class="mt-3 max-w-md text-paragraph-base leading-8 text-muted">
      {{ content.description }}
    </p>

    <!-- آدرس درخواستی: فقط برای ۴۰۴ و وقتی مسیر واقعی وجود دارد -->
    <p
      v-if="statusCode === 404 && route.fullPath !== '/'"
      class="mt-4 flex max-w-full flex-wrap items-center justify-center gap-1.5 text-xs text-dimmed"
    >
      <span>آدرس درخواستی:</span>
      <code
        dir="ltr"
        class="max-w-full truncate rounded-sm bg-elevated px-2 py-1 font-mono text-xs text-muted ring-1 ring-default/60"
      >{{ route.fullPath }}</code>
    </p>

    <div class="mt-8 flex flex-wrap items-center justify-center gap-3">
      <UButton
        size="xl"
        color="primary"
        leading-icon="i-lucide-house"
        @click="goHome"
      >
        بازگشت به خانه
      </UButton>

      <UButton
        v-if="canRetry"
        size="xl"
        color="neutral"
        variant="outline"
        leading-icon="i-lucide-rotate-cw"
        @click="retry"
      >
        تلاش دوباره
      </UButton>
    </div>

    <!-- ── جزئیات فنی: فقط توسعه‌دهنده، هرگز در نسخهٔ نهایی ────────── -->
    <details
      v-if="isDev && technicalDetails"
      class="mt-12 w-full max-w-2xl text-start"
    >
      <summary
        class="cursor-pointer text-sm font-medium text-muted hover:text-highlighted"
      >
        جزئیات فنی (فقط در محیط توسعه)
      </summary>
      <pre
        dir="ltr"
        class="mt-3 max-h-64 overflow-auto rounded-xl bg-elevated p-4 text-start font-mono text-xs leading-6 whitespace-pre-wrap text-muted ring-1 ring-default/60"
      >{{ technicalDetails }}</pre>
    </details>
  </main>
</template>
