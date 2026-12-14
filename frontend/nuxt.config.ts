// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  runtimeConfig: {
    // Vercel Services injects NUXT_AUTH_API_BASE at runtime. Standalone deployments must set it explicitly.
    authApiBase: "",
    // Secure cookies automatically in deployed HTTPS production.
    // Set NUXT_AUTH_COOKIE_SECURE=true behind HTTPS; false in local HTTP development.
    authCookieSecure: process.env.NODE_ENV === 'production',
    public: {
      siteUrl: "",
      // Enable only after the HTTPS gateway and staff intake are ready.
      courseRegistrationEnabled: false,
      contactFormEnabled: false,
      authSessionsEnabled: false,
    },
  },

  routeRules: {
    "/**": { headers: { "X-Robots-Tag": "noindex, nofollow" } },
    "/test/**": { redirect: "/" },
    "/account": { headers: { "Cache-Control": "private, no-store" } },
    "/auth/**": { headers: { "Cache-Control": "private, no-store" } },
    "/api/auth/**": { headers: { "Cache-Control": "private, no-store" } },
  },

  experimental: {
    appManifest: true,
  },

  // ویندوز: باگ شناخته‌شدهٔ Nuxt 4.6.0 (nuxt/nuxt#36467) — Nitro روی ویندوز به‌دلیل
  // مسیرهای backslash رندرر SSR را inline نمی‌کند و ماژول‌های stubِ بسته به‌جای
  // ماژول‌های virtual استفاده می‌شوند و همه‌ی صفحه‌ها 500 می‌شوند.
  // با انتشار نسخهٔ بعدیِ Nuxt (یا ادغام nitrojs/nitro#4732) این بلوک قابل حذف است.
  nitro: {
    externals: {
      inline: [/[\\/]node_modules[\\/]nuxt[\\/]dist[\\/]/],
    },
  },

  app: {
    head: {
      htmlAttrs: {
        dir: "rtl",
        lang: "fa",
      },
      title: "منشور پلاس",
      titleTemplate: "%s | منشور پلاس",
      meta: [
        { charset: "utf-8" },
        { name: "viewport", content: "width=device-width, initial-scale=1" },
      ],
    },
  },
  // اگر از @nuxt/ui استفاده می‌کنید، این خط هم کمک می‌کند:
  ui: {
    fonts: false,
  },
  modules: ["@nuxt/ui", "@nuxtjs/color-mode", "@pinia/nuxt", "nuxt-aos" , "@tresjs/nuxt", "nuxt-lucide-icons"],

  css: ["~/assets/css/main.css", "~/assets/css/custom.css"],

  compatibilityDate: "2025-07-15",
  devtools: { enabled: false },
});
