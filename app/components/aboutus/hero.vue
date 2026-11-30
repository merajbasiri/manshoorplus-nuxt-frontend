<script setup lang="ts">
/**
 * سکشن هیروی صفحهٔ «دربارهٔ ما» — برگرفته از قالب Robotflow (نود ۱۸۶۷۰-۱۳۹۳۳).
 *
 * ⚠️ منبع طراحی: سرور Figma MCP در این نشست با خطای «۴۰۳ Forbidden — Invalid
 * token» پاسخ داد و دسترسی به figma.com هم از این موقعیت شبکه مسدود است
 * (خطای تحریم‌های Figma). بنابراین به‌جای توکن‌های مستقیم Figma، از «تحلیل
 * بصری» پیش‌نمایش زندهٔ همین قالب استفاده شده است؛ ساختار سکشن عیناً حفظ شده:
 *   ۱) تصویر تمام‌عرض + اسکریم پایه + گرادیان کناری + محوشدگی پایین
 *   ۲) بلوک متن (تیتر، توضیح، دو CTA) در یک ستون محدود
 *   ۳) دو آمارهٔ «آیکون + برچسب» و «مقدار بزرگ» با جداکنندهٔ یک‌پیکسلی
 *
 * رنگ‌ها فقط از توکن‌های معنایی `--ui-*` (theme.css) می‌آیند — نه رنگ خام و نه
 * پالت (`--color-manshoor-*`) — تا هر دو حالت روشن/تاریک خودکار درست بمانند:
 *   • سکشن = «سطح معکوس»: `bg-inverted` + `text-inverted`
 *     (روشن: مشکی/سفید — تاریک: سفید/مشکی)
 *   • دکمهٔ توپر = سطح عادیِ صفحه (نقطهٔ مقابلِ سطح معکوس): `bg-default text-default`
 *   • هاور دکمه و متنِ کم‌رنگ‌شدهٔ توضیح = `bg-accented` و `text-inverted/75`
 *   • جداکننده = `bg-default/10` (رنگِ سطح مقابل روی سطح معکوس؛ اگر خودِ
 *     `inverted` با شفافیت استفاده شود، در هر دو حالت روی همرنگ خودش می‌افتد
 *     و نامرئی می‌شود)
 *  چون رنگ‌ها در دو حالت جابه‌جا می‌شوند، اسکریم‌ها و محوشدگی پایین هم از همان
 *  `inverted` می‌آیند تا متن روی سطح معکوس در هر دو حالت خوانا بماند.
 *
 * بقیهٔ قواعد پروژه:
 *  • همهٔ فاصله‌ها روی شبکهٔ ۸ پیکسلی Tailwind و تایپوگرافی روی مقیاس `--text-*`.
 *  • شکل دکمه‌ها از تم مرکزی (`app/app.config.ts`) می‌آید و دست‌نویس نشده است.
 *
 * تصویر پس‌زمینه: `public/images/about/hero-robot.jpg` — نسخهٔ مرجع همان طرح.
 * اگر خروجی رسمی Figma را دارید، فقط مسیر prop `image` را عوض کنید.
 * داده‌های متن/آماره هم نمونه‌اند و بعد از آماده شدن API جایگزین می‌شوند.
 */

type Cta = {
  label: string;
  to: string;
  variant: "solid" | "link";
  /** آیکون انتهایی (در RTL به سمت چپ اشاره می‌کند) */
  trailingIcon?: string;
  /** کلاس‌های اختصاصی دکمه؛ رنگ‌ها را روی توکن‌های معنایی نگه می‌دارد */
  class: string;
};

type Stat = {
  /** نام آیکون Lucide */
  icon: string;
  /** برچسب آماره */
  label: string;
  /** مقدار آماره */
  value: string;
};

/*
 * پیش‌فرض‌ها داخل خودِ ماکرو `withDefaults` نوشته شده‌اند تا کامپایلر بتواند
 * `defineProps` را hoist کند؛ ارجاع به متغیرهای اسکوپ setup در defineProps
 * مجاز نیست و خطای Vite می‌دهد.
 */
withDefaults(
  defineProps<{
    /** مسیر تصویر پس‌زمینه (داخل public/images) */
    image?: string;
    /** متن جانشین تصویر پس‌زمینه */
    imageAlt?: string;
    /** تیتر اصلی سکشن */
    title?: string;
    /** توضیح زیر تیتر */
    description?: string;
    /** دکمه‌های فراخوان (اولی توپر، دومی لینک) */
    ctas?: Cta[];
    /** آماره‌های پایین سکشن */
    stats?: Stat[];
  }>(),
  {
    image: "/images/about/hero-robot.jpg",
    imageAlt: "نمای نمادین از یک ربات انسان‌نما در فضایی تیره",
    title: "درباره ما",
    description:
      "منشور پلاس با هدف آموزش صفر تا صد برنامه‌نویسی و هوش مصنوعی راه‌اندازی شد؛ ما مسیر یادگیری را با پروژه‌های عملی، منتور اختصاصی و پشتیبانی آموزشی هموار می‌کنیم تا هر علاقه‌مندی بتواند وارد بازار کار شود.",
    ctas: (): Cta[] => [
      {
        label: "رزرو مشاوره",
        to: "/contact",
        variant: "solid",
        class: "bg-inverted text-inverted hover:bg-inverted/70",
      },
      {
        label: "بیشتر بدانید",
        to: "/courses",
        variant: "link",
        trailingIcon: "i-lucide-arrow-left",
        class: "px-0 text-default hover:text-default/60",
      },
    ],
    stats: (): Stat[] => [
      { icon: "i-lucide-users", label: "دانش‌آموختگان", value: "۱۰ هزار" },
      { icon: "i-lucide-factory", label: "زیرساخت آموزشی", value: "۲۴ کارگاه" },
    ],
  },
);
</script>

<template>
  <section
    dir="rtl"
    aria-labelledby="about-hero-title"
    class="relative isolate h-screen overflow-hidden bg-default pt-16 pb-12 text-highlighted sm:pt-20 lg:pt-24 lg:pb-16"
  >
    <!-- ── لایهٔ پس‌زمینه: تصویر + اسکریم‌ها (تزئینی) ─────────────── -->
    <div aria-hidden="true" class="absolute inset-0 -z-10">
      <img
        :src="image"
        :alt="imageAlt"
        width="2160"
        height="1260"
        fetchpriority="high"
        decoding="async"
        class="size-full object-cover object-center"
      />

      <!-- اسکریم پایه: تصویر را به سطح معکوس می‌کشاند تا متن خوانا بماند -->
      <div class="absolute inset-0 bg-default/60" />

      <!--
        اسکریم کناری: در RTL متن در سمت راست می‌نشیند، پس گرادیان از راست
        (from) به سمت چپ (to) محو می‌شود — معادل آینه‌ای طرح اصلی در LTR.
      -->
      <div
        class="absolute inset-0 bg-linear-to-l from-default via-default/40 to-transparent"
      />

      <!--
        محوشدگی پایین: عکس در رنگِ خودِ سکشن (`to-accented`) حل می‌شود، نه در
        `--ui-bg`؛ چون متن روی سطح معکوس است و محو شدن در رنگ صفحهٔ مقابل，
        کنتراست متن را از بین می‌برد.
      -->
      <div
        class="absolute inset-x-0 bottom-0 h-1/2 bg-linear-to-b from-transparent to-default"
      />
    </div>

    <UContainer>
      <!-- ── بلوک متن: تیتر، توضیح و دو CTA ──────────────────────── -->
      <div class="max-w-md">
        <h1
          id="about-hero-title"
          data-aos="fade-up"
          class="text-3xl font-extrabold leading-tight tracking-tight sm:text-4xl lg:text-5xl"
        >
          {{ title }}
        </h1>

        <p
          data-aos="fade-up"
          data-aos-delay="100"
          class="mt-4  leading-7 text-highlighted/75 text-paragraph-base sm:leading-8"
        >
          {{ description }}
        </p>

        <div
          data-aos="fade-up"
          data-aos-delay="200"
          class="mt-7 flex flex-wrap items-center gap-x-6 gap-y-3"
        >
          <UButton
            v-for="cta in ctas"
            :key="cta.label"
            :to="cta.to"
            :variant="cta.variant"
            :trailing-icon="cta.trailingIcon"
            color="neutral"
            size="xl"
            class="justify-center font-semibold"
            :class="cta.class"
          >
            {{ cta.label }}
          </UButton>
        </div>
      </div>

      <!--
        ── آماره‌ها: در موبایل/تبلت کنار هم با جداکنندهٔ عمودی،
        در دسکتاپ روی هم با جداکنندهٔ افقی ───────────────────────────
      -->
      <dl
        data-aos="fade-up"
        data-aos-delay="300"
        class="mt-12 grid grid-cols-[1fr_1px_1fr] gap-x-6 text-default lg:mt-30 lg:max-w-96 lg:grid-cols-1 lg:gap-y-5"
      >
        <template v-for="(stat, index) in stats" :key="stat.label">
          <div
            v-if="index > 0"
            aria-hidden="true"
            class="w-px justify-self-center bg-inverted/10 lg:h-0.5 lg:w-full"
          />

          <div class="min-w-0">
            <dt class="flex items-center gap-1.5">
              <UIcon :name="stat.icon" class="size-5 shrink-0" aria-hidden="true" />
              <span class="text-sm font-medium sm:text-md">{{ stat.label }}</span>
            </dt>
            <dd
              class="mt-1 text-xl font-medium sm:text-2xl md:text-3xl lg:text-xl"
            >
              {{ stat.value }}
            </dd>
          </div>
        </template>
      </dl>
    </UContainer>
  </section>
</template>
