<template>
  <section
    class="relative isolate flex min-h-[70vh] flex-col items-center justify-center overflow-hidden bg-default px-4 py-16 sm:min-h-[80vh] lg:min-h-[85vh]"
  >
    <!-- Background Text (behind robot) -->
    <div
      class="pointer-events-none absolute inset-0 z-10 flex select-none items-start justify-center pt-6  "
      aria-hidden="true"
    >
      <h1
        class="whitespace-nowrap text-center font-black leading-none tracking-tight"
        style="font-size: clamp(2.8rem, 13vw, 14rem)"
      >
        <span class="bg-gradient-to-b from-secondary-600 via-secondary-500 to-transparent bg-clip-text text-transparent">
          منشور
        </span>
        <span class="bg-gradient-to-b from-primary-600 via-primary-500 to-transparent bg-clip-text text-transparent ps-2 sm:ps-4 lg:ps-8">
          پلاس
        </span>
      </h1>
    </div>

    <!-- Robot Image + CTAs Overlay -->
    <div class="relative z-20 flex w-full max-w-6xl flex-1 flex-col items-center justify-center">
      <!-- Robot -->
   <img
        src="/images/main/heroSection.webp"
        alt="ربات هوش مصنوعی منشور پلاس"
        width="1600"
        height="1000"
        fetchpriority="high"
        data-aos="slide-up"
        data-aos-delay="200"
        loading="eager"
        decoding="async"
        class="h-auto w-full max-w-[320px] md:pt-8 object-contain drop-shadow-2xl sm:max-w-xl md:max-w-2xl lg:max-w-4xl xl:max-w-5xl
               [mask-image:linear-gradient(to_bottom,black_65%,transparent_100%)]
               [-webkit-mask-image:linear-gradient(to_bottom,black_65%,transparent_100%)]"
      />

      <!-- CTAs - positioned over the image (lower part) -->
      <div
        class="absolute bottom-4 left-1/2 z-30 flex w-full max-w-lg -translate-x-1/2 flex-col items-center gap-3 px-4 sm:bottom-8 sm:max-w-none sm:flex-row sm:justify-center sm:gap-20 md:bottom-6"
      >
        <UButton
          to="/courses"
          color="primary"
          size="xl"
          icon="i-lucide-rocket"
          trailing-icon="i-lucide-arrow-left"
          class="w-full justify-center p-2 sm:w-auto"
        >
          شروع کنید
        </UButton>

        <UButton
          to="/about"
          color="neutral"
          variant="solid"
          size="xl"
          icon="i-lucide-book-open"
          trailing-icon="i-lucide-arrow-left"
          class="w-full justify-center p-2 font-bold sm:w-auto"
        >
          بیشتر بدانید
        </UButton>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
defineOptions({ name: "Hero" });
</script>