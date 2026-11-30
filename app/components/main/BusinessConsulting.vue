<script setup lang="ts">
type Feature = {
  title: string;
  description: string;
  icon: string;
  position: string;
  delay: string;
};

const features: Feature[] = [
  {
    title: "پروژه عملی",
    description: "انجام ۴ پروژه واقعی برای تقویت مهارت و تجربه عملی شما.",
    icon: "i-lucide-box",
    position: "lg:start-0 lg:top-0",
    delay: "100ms",
  },
  {
    title: "دریافت مدرک",
    description:
      "اخذ مدرک معتبر پایان دوره آکادمی تیولن بعد از انجام تمرین‌ها.",
    icon: "i-lucide-graduation-cap",
    position: "lg:start-[4%] lg:bottom-0",
    delay: "200ms",
  },
  {
    title: "مشاوره تخصصی",
    description:
      "بررسی مسیر یادگیری شما با راهنمایی مستقیم منتورهای آکادمی تیولن.",
    icon: "i-lucide-megaphone",
    position: "lg:end-0 lg:top-[9%]",
    delay: "100ms",
  },
  {
    title: "پشتیبانی",
    description: "دریافت همراهی و پاسخگویی تخصصی در تمام مراحل یادگیری.",
    icon: "i-lucide-users-round",
    position: "lg:end-[4%] lg:bottom-0",
    delay: "200ms",
  },
];
</script>

<template>
  <section
    dir="rtl"
    class="relative isolate overflow-hidden bg-default py-10 sm:py-8 lg:py-6"
  >
    <UContainer class="max-w-9/10!">
      <!-- Header -->
      <header class="mx-auto max-w-4xl text-center">
        <h2 class="text-3xl font-extrabold tracking-tight text-highlighted">
          مشاوره کسب و کار با
          <span class="text-secondary">منشور</span>
          <span class="text-primary">پلاس</span>
        </h2>

        <p
          class="mx-auto mt-2 max-w-4xl text-paragraph-base leading-8 text-muted"
        >
          با ثبت‌نام در دوره رایگان آکادمی منشور پلاس، می‌توانید فضای واقعی
          آموزش هوش مصنوعی و برنامه‌نویسی را با انجام پروژه عملی تجربه کنید و
          علاقه و توانایی خودتان را در این مسیر بسنجید.
        </p>

        <UButton
          to="#"
          color="primary"
          size="lg"
          trailing-icon="i-lucide-arrow-left"
          data-aos="fade-up"
          data-aos-delay="100"
          class="mx-auto mt-5 justify-center transition-transform duration-300 hover:-translate-y-0.5"
        >
          دریافت مشاوره کسب و کار
        </UButton>
      </header>

      <!-- Features layout -->
      <div
        class="relative mx-auto flex w-full flex-col gap-4 mt-4 lg:min-h-[460px] lg:block"
      >
        <!-- Center image -->
        <div
          class="relative order-first mx-auto flex aspect-[12/13] w-full max-w-[320px] items-center justify-center sm:max-w-[360px] lg:absolute lg:left-1/2 lg:top-1/2 lg:order-none lg:w-[clamp(250px,28vw,350px)] lg:max-w-none lg:-translate-x-1/2 lg:-translate-y-1/2"
        >
          <div
            aria-hidden="true"
            class="absolute inset-[12%] rounded-full bg-secondary/15 blur-3xl"
          />
          <div
            aria-hidden="true"
            class="absolute left-1/2 top-1/2 aspect-square w-[78%] -translate-x-1/2 -translate-y-1/2 rounded-full border border-primary/10"
          />
          <div
            aria-hidden="true"
            class="absolute left-1/2 top-1/2 aspect-square w-[62%] -translate-x-1/2 -translate-y-1/2 rounded-full border border-dashed border-primary/20 motion-safe:animate-[spin_35s_linear_infinite]"
          />

          <img
            src="/images/main/BusinessConsultingImage.webp"
            alt="موبایل و ربات هوش مصنوعی تیولن"
            width="720"
            height="760"
            fetchpriority="high"
            loading="lazy"
            data-aos="zoom-in"
            data-aos-delay="120"
            class="relative z-10 size-full object-contain drop-shadow-2xl motion-safe:animate-[float_6s_ease-in-out_infinite]"
          />
        </div>

        <!-- Feature cards -->
        <UPageCard
          v-for="feature in features"
          :key="feature.title"
          :title="feature.title"
          :description="feature.description"
          variant="naked"
          spotlight
          class="w-full border border-default/60 p-4 shadow-lg shadow-primary/5 backdrop-blur-md transition-transform duration-300! hover:-translate-y-1 sm:p-5 lg:absolute lg:w-[min(35%,420px)] lg:min-h-[150px] lg:animate-[hero-enter_.7s_ease-out_both]"
          :class="feature.position"
          :style="{ animationDelay: feature.delay }"
        >
          <template #leading>
            <div
              class="flex size-12 shrink-0 items-center justify-center rounded-2xl bg-primary/10 text-primary transition-transform duration-300 group-hover:scale-110"
            >
              <UIcon :name="feature.icon" class="size-7" />
            </div>
          </template>
        </UPageCard>
      </div>
    </UContainer>
  </section>
</template>

<style scoped>
@keyframes hero-enter {
  from {
    opacity: 0;
    transform: translateY(16px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes float {
  0%,
  100% {
    translate: 0 0;
  }

  50% {
    translate: 0 -10px;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
  }
}
</style>
