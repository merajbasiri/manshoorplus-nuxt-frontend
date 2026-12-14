<script setup lang="ts">
/**
 * سربرگ کاملاً واکنش‌گرا و راست‌به‌چپ (RTL) — «منشور دانش»
 *
 * فرض‌های این فایل (Assumptions):
 * 1. dir="rtl" روی <html> در nuxt.config تنظیم شده است؛ چیدمان آینه‌ای است:
 *    در RTL، اسلات left در سمت «راست» فیزیکی و اسلات right در سمت «چپ» فیزیکی رندر می‌شود؛
 *    پس لوگو در اسلات left می‌نشیند تا در سمت راست قرار گیرد.
 * 2. src="#" برای لوگو یک placeholder است (طبق الزام)؛ تا افزودن لوگوی واقعی،
 *    تصویرِ خراب پس از رویداد error پنهان می‌شود تا آیکون شکسته دیده نشود.
 * 3. هر ۸ آیتم منو فعلاً به "/" می‌روند و برچسب‌ها placeholder فارسی هستند (طبق الزام).
 * 4. رنگ‌ها هاردکد نمی‌شوند؛ فقط کلاس‌های معنایی توکن‌ها (text-highlighted، text-primary و…)
 *    و پیکربندی رنگی Nuxt UI (color/variant) استفاده می‌شود.
 * 5. چون همه آیتم‌ها به "/" می‌روند و مسیر فعلی هم "/" است، تغییر مسیر رخ نمی‌دهد؛
 *    بنابراین با onSelect منوی موبایل دستی بسته می‌شود.
 */

import type { NavigationMenuItem } from "@nuxt/ui";

const appConfig = useAppConfig();
const colorMode = useColorMode();
const { user, fetchUser } = useAuth();
onMounted(() => { void fetchUser().catch(() => {}); });

/** باز/بسته بودن منوی موبایل (از طریق v-model:open روی UHeader) */
const menuOpen = ref(false);

function closeMenu() {
  menuOpen.value = false;
}

/** برچسب دسترس‌پذیری دکمه تغییر تم، متناسب با حالت فعلی */
const colorModeLabel = computed(() =>
  colorMode.value === "dark" ? "تغییر به حالت روشن" : "تغییر به حالت تاریک",
);

/** پنهان‌کردن تصویر placeholder لوگو در صورت خطا (src="#") */
function hideLogoPlaceholder(event: Event) {
  const img = event.currentTarget as HTMLImageElement;
  img.style.display = "none";
}

/** دقیقاً ۸ آیتم ناوبری؛ همه با to="/" (طبق الزام) */
const navItems: NavigationMenuItem[] = [
  { label: "خانه", to: "/", onSelect: closeMenu },
  { label: "چرا ما ؟", to: "/about", onSelect: closeMenu },
  { label: "دوره‌ها", to: "/courses", onSelect: closeMenu },
  { label: "دستیار دوره‌ها", to: "/chat", onSelect: closeMenu },
  { label: "وبلاگ", to: "/blog", onSelect: closeMenu },
  { label: "تیم ما", to: "/", onSelect: closeMenu },
  { label: "تماس با ما", to: "/contactUs", onSelect: closeMenu },
  { label: "سوالات متداول", to: "/", onSelect: closeMenu },
];
</script>

<template>
  <!--
    UHeader به‌صورت پیش‌فرض <header> رندر می‌کند (semantic) و toggle/منوی موبایل داخلی دارد.
    - toggle-side="right": در RTL دکمه همبرگری در سمت چپ فیزیکی (کنار لبه صفحه) قرار می‌گیرد.
    - mode="slideover" + side="left": منوی موبایل از همان سمت همبرگری باز می‌شود.
    - ‏ui.container: حذف max-w تا سربرگ تمام‌عرض باشد (الزام ۶).
  -->
  <UHeader
    v-model:open="menuOpen"
    dir="rtl"
    title="منشور دانش"
    to="/"
    mode="slideover"
    :menu="{ side: 'left', title: 'منوی اصلی' }"
    toggle-side="right"
  >
    <!-- لوگو: در RTL اسلات left در سمت راست فیزیکی رندر می‌شود (الزام ۵) -->
    <template #left>
      <ULink
        to="/"
        aria-label="منشور دانش — صفحه اصلی"
        class="flex shrink-0 items-center gap-2 rounded-md p-1 focus-visible:outline-3"
      >
        <!-- فرض ۲: لوگوی placeholder تا افزودن لوگوی واقعی -->
        <img
          src="/images/logo.png"
          alt=""
          aria-hidden="true"
          class="h-11 w-auto"
          @error="hideLogoPlaceholder"
        />
        <div class="tracking-tight text-lg mt-0.5 font-extrabold">
          <span
            class="whitespace-nowrap   text-primary transition-colors hover:text-secondary"
          >
            منشور
          </span>
          <span
            class="whitespace-nowrap text-secondary transition-colors hover:text-primary"
          >
            پلاس
          </span>
        </div>
      </ULink>
    </template>

    <!--
      ناوبری افقی دسکتاپ (مرکز؛ فقط از lg به بالا نمایان — رفتار پیش‌فرض center در UHeader).
      dir="rtl": پیش‌فرض reka-ui جهت را ltr می‌گذارد؛ با این prop ترتیب آیتم‌ها برعکس می‌شود.
    -->
    <UNavigationMenu
      as="nav"
      dir="rtl"
      aria-label="ناوبری اصلی"
      orientation="horizontal"
      :items="navItems"
      variant="link"
      color="primary"
      highlight
      highlight-color="secondary"
      class="min-w-0"
    />

    <!-- دکمه تغییر حالت رنگ (الزام ۴): در RTL سمت چپ فیزیکی -->
    <template #right>
      <UColorModeButton
        square
        :aria-label="colorModeLabel"
        data-slot="color-mode"
      />
      <UButton
        size="lg"
        variant="solid"
        :to="user ? '/account' : '/auth/login'"
        :label="user ? 'حساب کاربری' : 'ورود / ثبت‌نام'"
        color="secondary"
      />
    </template>

    <!-- دکمه همبرگری موبایل با aria-label فارسی (الزام ۷ و ۸) -->
    <template #toggle="{ open, toggle }">
      <UButton
        color="neutral"
        variant="ghost"
        square
        :icon="open ? appConfig.ui.icons.close : appConfig.ui.icons.menu"
        :aria-label="open ? 'بستن منو' : 'باز کردن منو'"
        data-slot="toggle"
        class="lg:hidden"
        @click="toggle"
      />
    </template>

    <!-- ناوبری عمودی داخل منوی کشویی موبایل (بدون overflow افقی) -->
    <template #body>
      <UNavigationMenu
        as="nav"
        dir="rtl"
        aria-label="ناوبری موبایل"
        orientation="vertical"
        :items="navItems"
      />
    </template>
  </UHeader>
</template>
