<script setup lang="ts">
/**
 * «بنر خبرنامهٔ بلاگ» — Section CTA / V3 از تمپلیت Robotflow
 * (Figma: node 18691:15774).
 *
 * - تماماً ایستا است: API این بخش هنوز آماده نیست، پس متن‌ها دقیقاً همان
 *   کپیِ فیگما هستند و هیچ fetch / state / فرمی در کار نیست.
 * - رنگ‌های تیرهٔ ثابتِ بنر (که در هر دو تم عوض نمی‌شوند) مثل فوتر روی
 *   توکن‌های `--app-cta-*` سوار شده‌اند؛ هیچ hex خامی در قالب نیست.
 * - تصویر پس‌زمینه از خودِ نود فیگما خروجی گرفته شده (با ماسک شفافیتِ
 *   طراحی‌شده) و در `public/image/` نگه‌داری می‌شود.
 * - متن انگلیسیِ طرح LTR است، پس `dir="ltr"` روی ریشهٔ کامپوننت می‌ماند.
 */
defineOptions({ name: "BlogHero" });
</script>

<template>
  <section
    dir="ltr"
    class="relative isolate overflow-hidden rounded-b-cta bg-cta-bg"
  >
    <!--
      تصویر تزئینیِ لپ‌تاپ — خروجیِ گروه "Mask group" از فیگما (۲۴۶۲×۱۴۱۶).
      بالای fold است؛ eager + fetchpriority تا LCP عقب نیفتد.
      در موبایل/تبلت طرحِ موبایلی در فیگما وجود ندارد، پس پنهان می‌شود.
    -->
    <img
      src="/image/blog-hero-artwork.png"
      alt=""
      aria-hidden="true"
      width="2462"
      height="1416"
      loading="eager"
      fetchpriority="high"
      class="pointer-events-none absolute -right-45 -top-6 z-0 hidden w-308 max-w-none select-none lg:block"
    >

    <!-- کانتینر ۱۲۸۰ فیگما (max-w-7xl)؛ متن دقیقاً از لبهٔ چپِ آن شروع می‌شود. -->
    <div
      class="relative z-10 mx-auto flex w-full max-w-7xl items-center px-6 py-16 lg:min-h-180 lg:px-0 lg:py-28"
    >
      <!-- ستون متنِ ۵۱۶px طرح -->
      <div class="w-full lg:w-129">
        <h1
          class="text-5xl leading-(--app-font-line-display) font-medium text-(--ui-color-neutral-0)"
        >
          Stay up to date
        </h1>

        <p class="mt-4 text-lead text-cta-muted">
          Lorem ipsum dolor sit amet consectetur vel pharetra nulla a varius ac
          cras et est nec elementum ut facilisi tortor mi duis non.
        </p>

        <!--
          فیلد خبرنامه: قرصِ ۴۰۹px طرح از خودِ UInput ساخته می‌شود
          (root = قرص، trailing = دکمهٔ Subscribe مثل space-between طرح).
        -->
        <UInput
          placeholder="Enter your email"
          aria-label="Email address"
          variant="none"
          fixed
          class="mt-6 w-full transition-shadow lg:w-102"
          :ui="{
            root: 'rounded-full bg-cta-field py-2 ps-6 pe-2 text-(--ui-color-neutral-0) focus-within:ring-2 focus-within:ring-primary-500/70',
            base: 'min-h-9 ps-0 pe-36 py-2 text-lead leading-tight placeholder:text-cta-muted ring-0 hover:ring-0 focus:ring-0 focus:shadow-none hover:shadow-none dark:ring-0 dark:hover:ring-0 dark:focus:ring-0 dark:focus:shadow-none',
            trailing: 'pe-2',
          }"
        >
          <template #trailing>
            <UButton
              label="Subscribe"
              size="lg"
              class="bg-(--ui-color-neutral-0) px-6 font-medium text-(--app-cta-label) hover:bg-(--ui-color-neutral-0)/90 active:bg-(--ui-color-neutral-0)/90 focus-visible:outline-primary"
              :ui="{ label: 'text-lead leading-tight' }"
            />
          </template>
        </UInput>
      </div>
    </div>
  </section>
</template>
