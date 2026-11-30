<script setup lang="ts">
// Nuxt UI پیش‌فرض از لوکال «en» با جهت ltr استفاده می‌کند. چون کل سایت راست‌به‌چپ
// است، لوکال فارسی (fa-IR، dir: rtl) را به UApp می‌دهیم؛ این کار هم برچسب‌های
// دسترس‌پذیری کامپوننت‌ها را فارسی می‌کند و هم باعث می‌شود UCarousel (embla) با
// جهت rtl مقداردهی شود — بدون آن، اسلایدها در چیدمان rtl جابه‌جا نمی‌شدند.
import { fa_ir } from '@nuxt/ui/locale'
</script>

<template>
  <UApp :locale="fa_ir" >
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </UApp>
</template>
