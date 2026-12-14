<script setup lang="ts">
import { registrationEnabled } from '~~/shared/course-registration.mjs'
const config = useRuntimeConfig()
const enabled = computed(() => registrationEnabled(config.public.contactFormEnabled))
</script>
<template>
  <section dir="rtl" aria-labelledby="contact-methods-title" class="bg-default px-4 py-12 sm:px-6 lg:px-10">
    <div class="mx-auto max-w-7xl rounded-2xl border border-default p-6">
      <h2 id="contact-methods-title" class="text-2xl font-semibold">راه‌های ارتباط با ما</h2>
      <p class="mt-4 text-muted leading-7">اطلاعات تماس مستقیم پس از تأیید مرکز در این بخش منتشر می‌شود.</p>
      <UButton v-if="enabled" to="#form" class="mt-4" icon="i-lucide-mail">ارسال پیام از طریق فرم</UButton>
    </div>
  </section>
</template>
