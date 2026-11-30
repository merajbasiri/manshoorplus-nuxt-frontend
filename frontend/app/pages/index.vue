<script lang="ts" setup>
useHead({
  title: "خانه",
});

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
