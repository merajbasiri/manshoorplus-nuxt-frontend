<template>
  <section
    class="relative isolate grid min-h-[400px] grid-cols-1 overflow-hidden text-default lg:max-h-[560px] lg:grid-cols-2"
  >
    <!-- Background image -->
    <!-- <div class="absolute inset-0 -z-20" aria-hidden="true">
      <img
        src="/images/main/stats.png"
        alt="bot body"
        class="h-full w-full object-cover object-center opacity-80 lg:object-left"
        width="1600"
        height="1000"
        fetchpriority="high"
      />
    </div> -->

    <!-- Dark overlay -->
    <!-- <div
      class="absolute inset-0 -z-10 bg-gradient-to-r from-default/10 via-default/40 to-default lg:from-default/20 lg:via-default/60 lg:to-default"
      aria-hidden="true"
    /> -->

    <!-- Left visual column -->
    <div
      data-aos="fade-right"
      class="hidden min-h-[400px] lg:block"
      aria-hidden="true"
    >
      <img
        src="/images/main/stats.png"
        loading="lazy"
        alt=""
        class="h-full w-full object-cover object-center [mask-image:linear-gradient(to_bottom,black_30%,transparent_100%),linear-gradient(to_right,black_80%,transparent_100%)] [mask-composite:intersect]"
      />
    </div>

    <!-- Right content column -->
    <div
      class="grid content-start gap-8 px-6 py-16 sm:px-10 sm:py-20 lg:content-start lg:px-12 lg:py-20 xl:px-16"
    >
      <!-- Introduction -->
      <div class="grid gap-6" data-aos="fade-up">
        <h2
          class="max-w-xl font-extrabold leading-normal tracking-tight text-4xl"
        >
          ثبت نام در
          <span class="text-secondary">منشور</span>
          <span class="text-primary">دانش</span>
        </h2>

        <p class="max-w-xl leading-7 text-pri text-md sm:leading-8">
          لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ و با استفاده
          از طراحان گرافیک است چاپگرها و متون بلکه روزنامه و مجله در ستون و
          سطرآنچنان که لازم است
        </p>

        <div>
          <UButton
            to="#"
            color="neutral"
            variant="solid"
            size="xl"
            class="rounded-full"
            icon="i-lucide-accessibility"
          >
            مشاهده دوره ها
          </UButton>
        </div>
      </div>

      <!-- Statistics grid -->
      <div
        class="grid grid-cols-2 gap-6 pt-2 sm:gap-10"
        data-aos="fade-up"
        data-aos-delay="200"
      >
        <!-- stats -->
        <div class="grid content-start gap-3">
          <div class="grid grid-cols-[auto_1fr] items-center gap-2">
            <UIcon
              name="i-lucide-dumbbell"
              class="size-5 shrink-0"
              aria-hidden="true"
            />

            <h3 class="text-lg font-medium">دوره ها</h3>
          </div>

          <p class="text-lg font-semibold tracking-tight">
            بیش از 
            <span class="text-secondary">50</span> دوره آموزشی
          </p>
        </div>

        <!-- Runtime -->
        <div class="grid content-start gap-3">
          <div class="grid grid-cols-[auto_1fr] items-center gap-2">
            <UIcon
              name="i-lucide-footprints"
              class="size-5 shrink-0"
              aria-hidden="true"
            />

            <h3 class="text-lg font-medium">ارائه مدرک</h3>
          </div>

          <p class="text-lg font-semibold tracking-tight">از <span class="text-secondary">مجتمع فنی تهران</span></p>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
defineOptions({
  name: "StatsSection",
});
</script>
