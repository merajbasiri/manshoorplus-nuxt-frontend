<script setup lang="ts">
interface FaqItem {
  value: string;
  label: string;
  content: string;
}

interface Props {
  title?: string;
  subtitle?: string;
  items: FaqItem[];
}

const props = withDefaults(defineProps<Props>(), {
  title: "سوالات متداول",
  subtitle: "",
});

// ✅ مرجع پایدار برای UAccordion - از re-render های بی‌مورد جلوگیری می‌کند
const accordionItems = computed(() =>
  props.items.map(({ value, label, content }) => ({ value, label, content })),
);

// ✅ استایل کارتی این کامپوننت - فقط override های لازم
// بقیه (trigger hover/focus، بدنه، آیکون‌ها) از app.config می‌آید
const accordionUi = {
  root: "flex w-full flex-col gap-2",
  item: [
    // border-none برای null کردن border-b که در app.config هست
    "rounded-2xl border-none bg-muted",
    "px-4 py-3 sm:px-8",
    "transition-colors duration-200",
    "data-[state=open]:bg-elevated",
    "data-[state=open]:shadow-(--app-shadow-card)",
  ].join(" "),
  trigger: "sm:text-lg", // فقط سایز موبایل را با base هم‌تراز می‌کند
  trailingIcon: "size-6", // آیکون بزرگ‌تر برای کارت
} as const;
</script>

<template>
  <section dir="rtl" class="bg-default py-12 sm:py-16 lg:py-24">
    <UContainer>
      <div class="grid grid-cols-1 gap-8 lg:grid-cols-12 lg:gap-12">
        <!-- Header -->
        <div class="lg:col-span-4">
          <h2
            class="text-3xl font-extrabold leading-tight text-highlighted sm:text-4xl lg:text-5xl"
          >
            {{ title }}
          </h2>
          <p v-if="subtitle" class="mt-4 text-paragraph-base text-muted">
            {{ subtitle }}
          </p>
        </div>

        <!-- FAQ -->
        <div class="min-w-0 lg:col-span-8">
          <UAccordion
            :items="accordionItems"
            type="single"
            collapsible
            :ui="accordionUi"
          />
        </div>
      </div>
    </UContainer>
  </section>
</template>
