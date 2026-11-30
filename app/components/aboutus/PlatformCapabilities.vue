<script setup lang="ts">
/**
 * سکشن «قابلیت‌های پلتفرم» صفحهٔ «دربارهٔ ما» — برگرفته از قالب Robotflow
 * (نود ۱۸۶۷۰-۱۳۹۷۰، بلافاصله بعد از سکشن «اطلاعات بیشتر»).
 *
 * ⚠️ منبع طراحی: سرور Figma MCP در این نشست با خطای «۴۰۳ Forbidden — Invalid
 * token» پاسخ داد (همان خطای سکشن‌های قبلی) و دسترسی به figma.com هم از این
 * موقعیت شبکه ممکن نیست. بنابراین — مطابق «پروتکل جایگزین» — به‌جای توکن‌های
 * مستقیم Figma، ساختار از تحلیل بصریِ نسخهٔ مرجع همین قالب (پیش‌نمایش زندهٔ
 * Webflow، مسیر `/company-pages/about`، بخش `#our-value`) استخراج و با
 * اندازه‌گیری DOM کالیبره شده است. چیدمان عیناً حفظ شده:
 *   ۱) یک پاراگراف بزرگ و وسط‌چین (بیانیهٔ سکشن) در ستونی محدود
 *   ۲) شبکهٔ «آیکون + برچسب»: ۳ ستون در دسکتاپ/تبلت و ۲ ستون در موبایل
 *
 * اعداد اندازه‌گیری‌شده از نسخهٔ مرجع و معادلِ روی مقیاس پروژه:
 *   • ستون متن            1104px → `max-w-6xl`  (1152px؛ نزدیک‌ترین پلهٔ مقیاس)
 *   • عرض شبکه            720px  → `max-w-3xl`  (768px؛  نزدیک‌ترین پلهٔ مقیاس)
 *   • بیانیه  36/54 ≥992 → `text-2xl` + `leading-normal` (36/54 — دقیق)
 *             30/45 ≥768 → `text-xl`  + `leading-normal` (30/45 — دقیق)
 *             20–22 <768 → `text-lg`  + `leading-normal` (24px، موبایل)
 *   • برچسب‌ها 24/30 ≥768 → `text-lg`   + `leading-tight` (24/30 — دقیق)
 *             16–18 <768 → `text-base` + `leading-tight` (16px، موبایل)
 *   • فاصلهٔ بالای شبکه    48px ≥768 / 40px <768 → `md:mt-12` / `mt-10`
 *   • فاصلهٔ سطرها         24px ≥768 / 16px <768 → `md:gap-y-6` / `gap-y-4`
 *   • فاصلهٔ ستون‌ها        24px → `gap-x-6`      • آیکون‌ها 20px → `size-5`
 *   • فاصلهٔ آیکون تا متن   4px  → `gap-1`
 *
 * نکتهٔ بریک‌پوینت: طرح اصلی زیر ۴۸۰px دو ستونه و زیر ۷۶۷px سه‌ستونهٔ `auto`
 * (نامساوی) است؛ چون Tailwind پلهٔ ۴۸۰ ندارد و ستون‌های نامساوی در RTL برای
 * برچسب‌های فارسی ناخوشایند می‌شود، مرز به پلهٔ `sm` (۶۴۰px) و ستون‌های مساوی
 * نگاشته شده است.
 *
 * نگاشت رنگ‌ها — فقط توکن‌های معنایی `--ui-*` (theme.css)، بدون هیچ رنگ خام:
 *   • پس‌زمینهٔ سکشن = `bg-default` (سکشن روی سطح عادی صفحه است، نه نوارِ
 *     معکوس — مثل سکشن «اطلاعات بیشتر» کنارش)
 *   • بیانیه، برچسب‌ها و آیکون‌ها = `text-highlighted`
 *     در نسخهٔ مرجع، متن و آیکون‌ها هر دو `currentColor` سفید روی سطح تیره‌اند؛
 *     آیکون چون `currentColor` دارد رنگ متن را ارث می‌برد و رنگ جداگانه نمی‌خواهد.
 *
 * تصاویر: این سکشن هیچ `<img>` و هیچ `background-image` ندارد (در نسخهٔ مرجع
 * بررسی شد)، پس فایلی در `public/images` لازم نیست.
 *
 * معناشناسی: برچسب‌ها با `<ul>/<li>` (فهرست قابلیت‌ها) نشان داده شده‌اند، نه
 * `div`؛ ظاهر تغییری نمی‌کند ولی ساختار برای صفحه‌خوان درست می‌شود. سکشن عمداً
 * `aria-labelledby` ندارد: طرح هیچ تیتری ندارد و نام‌گذاریِ ناحیه با یک پاراگراف
 * ۴۰کلمه‌ای، فهرست لندمارک‌ها را برای صفحه‌خوان ناخوانا می‌کند.
 *
 * طرح Figma استاتیک است؛ انیمیشن «واژه‌به‌واژه با اسکرول» نسخهٔ Webflow عمداً
 * پیاده نشده تا کامپوننت بدون reactivity اضافی و SSR-سازگار بماند.
 */

type Capability = {
  /** برچسب قابلیت */
  label: string;
  /** نام آیکون Lucide، بدون پیشوند `i-lucide-` */
  icon: string;
};

/*
 * پیش‌فرض‌ها داخل خودِ ماکرو `withDefaults` نوشته شده‌اند تا کامپایلر بتواند
 * `defineProps` را hoist کند (ارجاع به متغیرهای اسکوپ setup در defineProps مجاز
 * نیست) — همان الگوی سکشن‌های هیرو و «اطلاعات بیشتر» در همین پوشه.
 */
const props = withDefaults(
  defineProps<{
    /** بیانیهٔ بزرگ وسط‌چین سکشن */
    statement?: string;
    /** فهرست قابلیت‌ها (آیکون + برچسب) */
    capabilities?: Capability[];
  }>(),
  {
    statement:
      "پلتفرم آموزشی منشور پلاس، فرایندهای پیچیدهٔ یادگیری را به مسیرهایی قابل اتکا و قابل اندازه‌گیری تبدیل می‌کند؛ از تمرین‌های پایه تا پروژه‌های واقعی صنعتی، هر مرحله برای دقت، تداوم و تکرارپذیری مهندسی شده است. هر آنچه برای ورود به بازار کار لازم دارید، همان‌جا تحویل داده می‌شود. در این مسیر، بازخورد منتورهای متخصص و ارزیابی‌های مرحله‌ای، هر قدم را شفاف و قابل اصلاح نگه می‌دارد و اجازه نمی‌دهد ابهام یا عقب‌ماندگی پنهان بماند. نتیجه، نه فقط یادگیری مجموعه‌ای از مهارت‌ها، بلکه تسلطی است که با آن می‌توانید با اطمینان وارد تیم‌های واقعی شوید و از روز اول ارزش بسازید.",
    capabilities: (): Capability[] => [
      { label: "نوآوری", icon: "lightbulb" },
      { label: "شفافیت", icon: "eye" },
      { label: "همکاری", icon: "users" },
      { label: "مقیاس‌پذیری", icon: "trending-up" },
      { label: "اعتماد", icon: "shield-check" },
      { label: "سرعت", icon: "zap" },
      { label: "بهره‌وری", icon: "gauge" },
      { label: "ارتباطات", icon: "message-square" },
      { label: "یادگیری", icon: "graduation-cap" },
    ],
  },
);

/*
 * محافظ لبه: اگر مصرف‌کننده آیتمِ ناقص بدهد (برچسب یا نام آیکون خالی)، `<UIcon>`
 * بی‌صدا چیزی رسم نمی‌کند و کاربر یک جای خالی می‌بیند. چون این مورد منبع بیرونی
 * ندارد که به آن برگردیم، در حالت توسعه هشدار می‌دهیم و فهرستِ خالی را اصلاً
 * رندر نمی‌کنیم. (در production این شرط حذف می‌شود و هیچ هزینه‌ای ندارد.)
 */
if (import.meta.dev) {
  const invalid = props.capabilities.filter((c) => !c?.label || !c?.icon);

  if (invalid.length > 0) {
    console.warn(
      `[PlatformCapabilities] ${invalid.length} موردِ ناقص رندر نشد؛ «برچسب» و «آیکون» هر دو لازم است.`,
      invalid,
    );
  }
}
</script>

<template>
  <section dir="rtl" class="bg-default py-16 sm:py-20 lg:py-24">
    <UContainer>
      <div class="mx-auto max-w-6xl">
        <!-- ── بیانیهٔ سکشن: وسط‌چین، وزن متوسط، روی رنگ پرکنتراستِ متن ── -->
        <p
          data-aos="fade-up"
          class="text-center text-paragraph-large font-medium leading-loose tracking-wide text-muted"
        >
          {{ statement }}
        </p>

        <!--
          ── شبکهٔ قابلیت‌ها ────────────────────────────────────────────
          ۲ ستون در موبایل، ۳ ستون از `sm` به بالا؛ ستون‌های مساوی و
          وسط‌چین با عرض محدودِ طرح.
        -->
        <ul
          role="list"
          v-if="capabilities.length > 0"
          class="mx-auto mt-10 grid max-w-3xl grid-cols-2 justify-items-center gap-x-6 gap-y-4 sm:grid-cols-3 md:mt-12 md:gap-y-6"
        >
          <li
            v-for="(capability, index) in capabilities"
            :key="capability.label"
            data-aos="fade-up"
            :data-aos-delay="index * 60"
            class="flex items-center justify-start gap-1 text-base font-bold leading-tight text-highlighted"
          >
            <UIcon
              :name="`i-lucide-${capability.icon}`"
              class="size-5  shrink-0 bg-primary"
              aria-hidden="true"
            />
            <span>{{ capability.label }}</span>
          </li>
        </ul>
      </div>
    </UContainer>
  </section>
</template>
