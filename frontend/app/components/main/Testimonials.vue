<script setup lang="ts">
import type { Testimonial } from "~/types/testimonial";

/**
 * «نظرات دانشجویان» — اسلایدر راست‌به‌چپ که هر بار یک نظر را روی نواری
 * وسط‌چین نشان می‌دهد و با نقطه‌ها / کشیدن انگشت / پخش خودکار جابه‌جا می‌شود.
 *
 * - هر اسلاید از `TestimonialSlide` می‌آید (یک نقل‌قول وسط‌چین + معرف دانشجو).
 * - رنگ‌ها و گردی‌ها از توکن‌های `--app-*` و رنگ‌های معنایی Nuxt UI می‌آیند.
 * - جهت اسلایدر از لوکال `fa_ir` با `dir: rtl` روی `UApp` می‌آید؛ بدون آن
 *   embla با مدل ltr مقداردهی می‌شد و اسلایدها عملاً جابه‌جا نمی‌شدند.
 */

/** دادهٔ آزمایشی شش دانشجو؛ بعد از آماده شدن API جای‌گزین می‌شود. */
const testimonials: Testimonial[] = [
  {
    id: 1,
    name: "سارا محمدی",
    role: "دانشجوی برنامه‌نویسی وب",
    avatar: "#",
    quote:
      "از صفر شروع کردم و حالا اولین پروژهٔ واقعی‌ام را آنلاین منتشر کرده‌ام. توضیح‌های گام‌به‌گام استاد باعث شد هیچ‌کجا وسط راه رها نکنم.",
  },
  {
    id: 2,
    name: "امیرحسین رضایی",
    role: "دانشجوی طراحی رابط کاربری",
    avatar: "#",
    quote:
      "بخش تایپوگرافی و چیدمان این دوره نگاهم را به طراحی محصول عوض کرد. تمرین‌های عملی دقیقاً همان چیزی بود که برای ورود به بازار کار لازم داشتم.",
  },
  {
    id: 3,
    name: "نگار کریمی",
    role: "دانشجوی توسعهٔ اپلیکیشن موبایل",
    avatar: "#",
    quote:
      "یک کدبیس مشترک برای اندروید و iOS یاد گرفتم و توانستم اپ تیم‌مان را سریع‌تر از برنامهٔ همیشگی بسازم. پشتیبانی آموزشی واقعاً سریع و دقیق بود.",
  },
  {
    id: 4,
    name: "علیرضا حسینی",
    role: "دانشجوی تحلیل داده",
    avatar: "#",
    quote:
      "از پاک‌سازی داده تا مصورسازی را کامل تمرین کردیم. الان گزارش‌های تحلیلی شرکت را خودم آماده می‌کنم و مدیرم هم از نتیجه راضی است.",
  },
  {
    id: 5,
    name: "مریم نوری",
    role: "دانشجوی دیجیتال مارکتینگ",
    avatar: "#",
    quote:
      "استراتژی جذب مشتری را روی کسب‌وکار واقعی خودم پیاده کردم و فروش آنلاین‌مان در سه ماه دو برابر شد. مثال‌های ایرانی دوره خیلی کمک کرد.",
  },
  {
    id: 6,
    name: "پویا صادقی",
    role: "دانشجوی جاوااسکریپت پیشرفته",
    avatar: "#",
    quote:
      "مفاهیمی مثل کلوزر و برنامه‌نویسی ناهمگام که همیشه برایم مبهم بودند، این‌جا بالاخره جا افتادند. حالا با اعتمادبه‌نفس در مصاحبهٔ فنی شرکت می‌کنم.",
  },
];

/** تا زمانی که کاربر «کاهش حرکت» نخواسته باشد، اسلایدر خودکار جلو می‌رود. */
const autoplay = ref<
  | false
  | { delay: number; stopOnMouseEnter: boolean; stopOnInteraction: boolean }
>(false);

onMounted(() => {
  const reduceMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;
  if (!reduceMotion) {
    autoplay.value = {
      delay: 6000,
      stopOnMouseEnter: true,
      stopOnInteraction: true,
    };
  }
});

/**
 * تنظیمات ظاهری `UCarousel` برای حالت «یک اسلاید در هر نما»:
 * - `container`/`item`: فاصلهٔ افقی پیش‌فرض تم (`-ms-4` و `ps-4`) که برای
 *   چند کارتِ کنار هم بود حذف می‌شود تا هر اسلاید دقیقاً به اندازهٔ نما و
 *   وسط‌چین باشد (در غیر این صورت اسلایدها کمکم از مرکز خارج می‌شدند).
 * - `dots`: از حالت شناور خارج و زیر اسلاید وسط‌چین می‌شود.
 * - `dot`: نقطهٔ فعال بزرگ‌تر و هم‌رنگ برند؛ نقطه‌های غیرفعال کم‌رنگ.
 * - `viewport`: فقط محور افقی پنهان می‌شود تا سایه‌ها/حاشیه‌ها بریده نشوند.
 */
const carouselUi = {
  viewport: "overflow-x-hidden text-md ",
  container: "ms-0 ",
  item: "ps-0",
  dots: "static mt-9 flex flex-wrap items-center justify-center  gap-3",
  dot: "size-2 bg-accented transition duration-[var(--app-duration-base)] ease-[var(--app-ease-out-soft)] data-[state=active]:size-3 data-[state=active]:bg-primary",
};
</script>

<template>
  <section dir="rtl" class="py-12 sm:py-16 ">
    <div class="mt-9 bg-muted py-12 sm:py-16">
      <div class="mx-auto  max-w-7xl px-4 sm:px-6 lg:px-8">
        <UCarousel
          v-slot="{ item }"
          data-aos="fade-up"
          data-aos-duration="400"
          class="mx-auto max-w-4xl"
          :items="testimonials"
          :ui="carouselUi"
          :autoplay="autoplay"
          align="center"
          loop
          dots
        >
          <TestimonialSlide :testimonial="item" />
        </UCarousel>
      </div>
    </div>
  </section>
</template>
