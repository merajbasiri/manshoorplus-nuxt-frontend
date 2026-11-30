<template>
  <section
    class="bg-transparent px-4 py-16 text-default sm:px-6 lg:px-8 lg:py-24"
  >
    <UContainer class="mx-auto w-full!">
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-3 lg:gap-6">
        <!-- Featured Card -->
        <article
          data-aos="fade-up"
          class="group relative col-span-1 grid min-h-[420px] overflow-hidden rounded-3xl bg-accented sm:min-h-[480px] lg:col-span-3 lg:min-h-[480px]"
        >
          <!-- Background Image -->
          <img
            src="/images/main/feature/business_analytics.webp"
            alt=""
            aria-hidden="true"
            class="absolute inset-0 h-full w-full object-cover transition-transform duration-700 group-hover:scale-105"
          />

          <!-- Overlay -->
          <!-- <div
            class="absolute inset-0 bg-gradient-to-t from-black/75 via-black/25 to-black/10"
            aria-hidden="true"
          /> -->

          <!-- Content -->
          <div
            class="relative z-10 grid content-end gap-4 p-6 sm:max-w-lg sm:p-8 lg:p-10"
          >
            <h2 class="text-3xl font-extrabold text-highlighted tracking-tight">
              مشاوره کسب و کار
            </h2>

            <p
              class="max-w-md text-sm leading-6 text-muted sm:text-base sm:leading-7"
            >
              لورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ و با
              استفاده از طراحان گرافیک است
            </p>

            <UButton
              size="md"
              color="neutral"
              variant="outline"
              icon="i-lucide-accessibility"
              label="قشار بده"
              class="w-1/4"
            />

            <UIcon
              name="i-lucide-accessibility"
              class="size-6"
              aria-hidden="true"
              
            />
          </div>
        </article>

        <!-- Intro / Key Features -->
        <div
          data-aos="fade-up"
          data-aos-delay="100"
          class="grid content-center gap-4 py-3 lg:pr-6"
        >
          <h2 class="text-3xl font-black tracking-tighter">
            <span class="text-primary">منشور</span>
            <span class="text-secondary -mt-6">دانش</span>
            برای آینده شما
          </h2>

          <p
            class="max-w-md text-base leading-6 text-muted sm:leading-7"
          >
            ورم ایپسوم متن ساختگی با تولید سادگی نامفهوم از صنعت چاپ و با
            استفاده از طراحان گرافیک است
          </p>

          <div>
            <UButton
              color="neutral"
              variant="solid"
              to="#"
              icon="i-lucide-accessibility"
              class=" px-6 mt-4"
            >
              درباره ما
            </UButton>
          </div>
        </div>

        <!-- Feature Card 1 -->
        <article
          data-aos="fade-up"
          data-aos-delay="200"
          class="group relative grid min-h-[300px] overflow-hidden rounded-3xl  sm:min-h-[340px] lg:min-h-[360px]"
        >
          <img
            src="/images/main/feature/teaching_programming.webp"
            alt=""
            aria-hidden="true"
            loading="lazy"
            class="absolute inset-0 h-full w-full object-cover transition-transform duration-700 group-hover:scale-105"
          />

          <!-- <div
            class="absolute inset-0 bg-gradient-to-t from-neutral-0/70 via-black/15 to-black/10"
            aria-hidden="true"
          /> -->

          <div class="relative z-10 grid content-end gap-3 p-6 sm:p-7">
            <UIcon name="i-lucide-brain" class="size-6" aria-hidden="true" />

            <h3 class="text-2xl font-extrabold tracking-tighter">
              آموزش برنامه نویسی
            </h3>
          </div>
        </article>

        <!-- Feature Card 2 -->
        <article
          data-aos="fade-up"
          data-aos-delay="300"
          class="group relative grid min-h-[300px] overflow-hidden rounded-3xl sm:min-h-[340px] lg:min-h-[360px]"
        >
          <img
            src="/images/main/feature/certificate.webp"
            alt=""
            aria-hidden="true"
            loading="lazy"
            class="absolute inset-0 h-full w-full object-cover transition-transform duration-700 group-hover:scale-105"
          />

          <!-- <div
            class="absolute inset-0 bg-gradient-to-t from-black/70 via-black/15 to-black/10"
            aria-hidden="true"
          /> -->

          <div class="relative z-10 grid content-end gap-3 p-6 sm:p-7">
            <UIcon name="i-lucide-move" class="size-6" aria-hidden="true" />

            <h3 class="text-2xl font-extrabold tracking-tight ">
              اخذ مدرک معتبر
            </h3>
          </div>
        </article>
      </div>
    </UContainer>
  </section>
</template>

<script setup lang="ts">
defineOptions({
  name: "FeaturesSection",
});
</script>
