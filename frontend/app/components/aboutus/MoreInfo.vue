<script setup lang="ts">
/**
 * سکشن «اطلاعات بیشتر» صفحهٔ «دربارهٔ ما» — برگرفته از قالب Robotflow.
 * تصاویر از props می‌آیند؛ ساختار گرید/aspect ریسپانسیو است تا در
 * موبایل کوچک‌تر و در تبلت/دسکتاپ متعادل نمایش داده شوند.
 */

withDefaults(
  defineProps<{
    title?: string;
    description?: string;

    /** تصویر افقی (ستون بزرگ) */
    image?: string;
    imageAlt?: string;
    imageWidth?: number | string;
    imageHeight?: number | string;

    /** تصویر عمودی بلند */
    imageTall?: string;
    imageTallAlt?: string;
    imageTallWidth?: number | string;
    imageTallHeight?: number | string;

    ctaLabel?: string;
    ctaTo?: string;
  }>(),
  {
    title: "ترویج آینده‌ای کارآمدتر",
    description:
      "ما در منشور پلاس مسیر یادگیری را طوری می‌چینیم که از همان هفتهٔ اول با تمرین‌های واقعی روبه‌رو شوید؛ پروژه‌های عملی، بازخورد منتور و کار روی ابزارهای روز بازار، فاصلهٔ میان آموزش و استخدام را کم می‌کند.",
    image: "/images/about/more-info-innovation.jpg",
    imageAlt:
      "مهندس منشور پلاس در کنار یک ربات انسان‌نما در کارگاه آکادمی",
    imageWidth: 1080,
    imageHeight: 731,
    imageTall: "/images/about/more-info-robot-lab.jpg",
    imageTallAlt: "نمای نزدیک از بازوی رباتیک در آزمایشگاه آکادمی",
    imageTallWidth: 992,
    imageTallHeight: 1224,
    ctaLabel: "رزرو مشاوره",
    ctaTo: "/contact",
  },
);
</script>

<template>
  <section
    dir="rtl"
    aria-labelledby="about-more-info-title"
    class="bg-default py-12 sm:py-14 lg:py-16"
  >
    <UContainer>
      <!-- ── ردیف سربرگ: تیتر + CTA ──────────────────────────────── -->
      <div
        data-aos="fade-up"
        class="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between"
      >
        <h2
          id="about-more-info-title"
          class="max-w-xl text-2xl font-extrabold leading-tight tracking-tight text-highlighted lg:text-3xl"
        >
          {{ title }}
        </h2>

        <UButton
          :to="ctaTo"
          class="self-start rounded-3xl text-semibold text-inverted w-[10rem] justify-center sm:self-center sm:shrink-0"
          color="primary"
          size="xl"
        >
          {{ ctaLabel }}
        </UButton>
      </div>

      <!--
        ── شبکهٔ محتوا (ریسپانسیو) ─────────────────────────────────
        • موبایل (< sm): هر دو تصویر تمام‌عرض و زیر هم؛ تصویر افقی با
          aspect-16/10 (کوتاه‌تر از 6/5)، تصویر عمودی با aspect-4/5 و
          max-h محدود تا صفحه را بلند نکند. متن زیر هر دو، تمام‌عرض.
        • sm به بالا: چیدمان ۷/۵ طرح — تصویر افقی ردیف ۱، تصویر عمودی
          دو ردیف را می‌پوشاند، متن زیر افقی.
      -->
      <div
        class="mt-6 grid grid-cols-12 gap-x-4 gap-y-5 sm:mt-8 sm:gap-x-6 sm:gap-y-10"
      >
        <!-- تصویر افقی -->
        <img
          :src="image"
          :alt="imageAlt"
          :width="imageWidth"
          :height="imageHeight"
          loading="lazy"
          decoding="async"
          data-aos="fade-up"
          data-aos-delay="100"
          class="col-span-12 aspect-16/10 w-full rounded-2xl object-cover sm:col-span-7 sm:col-start-1 sm:row-start-1 sm:aspect-3/2"
        />

        <!-- تصویر عمودی بلند -->
        <img
          :src="imageTall"
          :alt="imageTallAlt"
          :width="imageTallWidth"
          :height="imageTallHeight"
          loading="lazy"
          decoding="async"
          data-aos="fade-up"
          data-aos-delay="200"
          class="col-span-12 aspect-4/5 max-h-[22rem] w-full rounded-2xl object-cover sm:col-span-5 sm:col-start-8 sm:row-span-2 sm:row-start-1 sm:aspect-auto sm:max-h-none"
        />

        <!-- متن توضیح -->
        <p
          data-aos="fade-up"
          data-aos-delay="300"
          class="col-span-12 text-base leading-7 text-muted sm:col-span-7 sm:col-start-1 sm:row-start-2 sm:text-lg sm:leading-8 lg:max-w-xl"
        >
          {{ description }}
        </p>
      </div>
    </UContainer>
  </section>
</template>
