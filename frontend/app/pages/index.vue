<script lang="ts" setup>
usePublicSeo(() => ({ path: '/', title: 'آکادمی هوش مصنوعی و برنامه‌نویسی', description: 'منشور پلاس؛ آشنایی با دوره‌های آموزش هوش مصنوعی، پایتون، برنامه‌نویسی وب و اسکرچ و مسیر شروع یادگیری.' }))

const heroCtas = [
  {
    label: "شروع یادگیری",
    to: "/courses",
    variant: "solid" as const,
    icon: "i-lucide-rocket",
  },
  { label: "مشاهده دوره‌ها", to: "/courses", variant: "outline" as const },
];
</script>
<template>
  <MainHero/>
  <MainFeatures/>
  <MainStatsSection/>
  <MainLicenses/>
  <MainCourses/>
  <MainTestimonials/>
  <MainBusinessConsulting/>
  <MainFaq/>
</template>
