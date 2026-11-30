<script setup lang="ts">
import type { NavigationMenuItem } from '@nuxt/ui'

const year = computed(() => new Date().getFullYear())

const navItems: NavigationMenuItem[] = [
  { label: 'بلاگ', to: '/blog' },
  { label: 'مسیرهای یادگیری', to: '/courses' },
  { label: 'همکاری با ما', to: '/' },
  { label: 'دوره‌های رایگان', to: '/' },
]

const socialLinks: { icon: string; to: string; label: string }[] = [] // Add verified Manshoor Plus accounts only.
</script>

<template>
  <USeparator class="h-px" />

  <!-- Appearance is centralized in `app/app.config.ts` (`ui.footer`). -->
  <UFooter>
    <template #left>
      <div class="flex items-center gap-x-1">
        <UButton
          v-for="social in socialLinks"
          :key="social.label"
          :icon="social.icon"
          :to="social.to"
          target="_blank"
          color="neutral"
          variant="ghost"
          :aria-label="social.label"
          size="sm"
          class="text-(--app-footer-text) hover:text-primary"
        />
      </div>

      <USeparator orientation="vertical" class="h-5 mx-2" />

      <div class="flex items-center gap-x-1.5 text-sm text-(--app-footer-text)/80 whitespace-nowrap">
        <UIcon name="i-lucide-phone" class="size-4 text-primary" />
        <span>پشتیبانی: ۰۲۱۸۸۶۶۶۳۱۵۱</span>
      </div>
    </template>

    <UNavigationMenu
      :items="navItems"
      variant="link"
      class="text-(--app-footer-text)"
    />

    <template #right>
      <NuxtLink
        to="/"
        class="flex items-center gap-x-2 shrink-0"
        aria-label="منشور پلاس - صفحه اصلی"
      >
        <img
          src="/images/logo.png"
          alt="منشور پلاس"
          class="h-10 w-auto"
          width="40"
          height="40"
          loading="lazy"
        />
      </NuxtLink>
    </template>

    <template #top>
      <div class="max-w-5xl mx-auto text-center">
        <p class="text-sm text-(--app-footer-text)/70 leading-[2]">
          ، تیمی تشکیل شده از متخصصان در زمینه برنامه‌نویسی می‌باشد. این تیم با هدف
          چشاندن لذت کدنویسی و کمک به افراد علاقه‌مند این علم تشکیل شده است. دری
          آموزه‌های متعددی برای یادگیری تمام زبان‌های برنامه‌نویسی و مباحث دیگر این علم از جمله
          فریم‌ورک‌ها با بلاگ‌چنین و غیره، وجود دارد. هدف ما در  آموزش صفر تا صد
          برنامه‌نویسی به علاقه‌مندان همراه با مسیر یادگیری مفید و مختصر می‌باشد.
        </p>
      </div>
    </template>

    <template #bottom>
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <USeparator class="mb-6 bg-(--app-footer-text)/10" />
        <p class="text-center text-xs text-(--app-footer-text)/50">
          © {{ year }} منشور پلاس . تمامی حقوق محفوظ است.
        </p>
      </div>
    </template>
  </UFooter>
</template>
