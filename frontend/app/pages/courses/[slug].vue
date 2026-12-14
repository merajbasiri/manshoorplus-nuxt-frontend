<script setup lang="ts">
import type { CourseItem, DetailResponse } from '~/composables/useCatalog'
import { catalogImage } from '~/composables/useCatalog'
import RegistrationForm from '~/components/course/RegistrationForm.vue'
import { registrationEnabled } from '~~/shared/course-registration.mjs'
import { validDetailSlug, validDetailRecord, detailErrorStatus, descriptionText } from '~~/shared/seo.mjs'
definePageMeta({ key: route => route.path })
const route = useRoute()
const config = useRuntimeConfig()
const canRegister = computed(() => registrationEnabled(config.public.courseRegistrationEnabled))
if (!validDetailSlug(route.params.slug, 'course')) throw createError({ statusCode: 404, statusMessage: 'Course not found', fatal: true })
const slug = computed(() => encodeURIComponent(String(route.params.slug)))
const { data, status, error, refresh } = await useFetch<DetailResponse<CourseItem>>(() => '/api/catalog/courses/' + slug.value)
const course = computed(() => data.value?.data)
if (error.value || !validDetailRecord(course.value, String(route.params.slug))) {
  const statusCode = detailErrorStatus(error.value?.statusCode)
  throw createError({ statusCode, statusMessage: statusCode === 404 ? 'Course not found' : 'Catalog temporarily unavailable', fatal: true })
}
const image = computed(() => catalogImage(course.value?.image_url || course.value?.image))
usePublicSeo(() => ({
  path: '/courses/' + String(route.params.slug),
  title: course.value?.title || 'جزئیات دوره',
  description: descriptionText(course.value?.excerpt, course.value?.description, 'اطلاعات دوره ' + (course.value?.title || 'آموزشی') + ' در منشور پلاس؛ سطح دوره و راه ارتباط برای دریافت اطلاعات تکمیلی.'),
  image: image.value,
  kind: 'course',
  contentTitle: course.value?.title,
  contentDescription: descriptionText(course.value?.description, course.value?.excerpt),
}))
const levelNames: Record<string,string> = { beginner: 'مقدماتی', intermediate: 'متوسط', advanced: 'پیشرفته' }
</script>
<template>
  <UContainer class="py-12 space-y-6" dir="rtl">
    <UButton to="/courses" variant="ghost" icon="i-lucide-arrow-right">تمامی دوره‌ها</UButton>
    <p v-if="status === 'pending'" role="status">در حال دریافت اطلاعات...</p>
    <div v-else-if="error" role="alert">دریافت اطلاعات ناموفق بود. <UButton @click="refresh()">تلاش دوباره</UButton></div>
    <UCard v-else-if="course" class="space-y-6">
      <img v-if="image" :src="image" :alt="course.title" class="w-full max-h-80 object-cover rounded-xl" />
      <UBadge v-if="course.category">{{ course.category.name }}</UBadge>
      <h1 class="mt-4 text-3xl font-bold">{{ course.title }}</h1>
      <p class="mt-4 whitespace-pre-wrap leading-8">{{ course.description || course.excerpt || 'توضیحات تکمیلی هنوز اعلام نشده است.' }}</p>
      <dl class="grid grid-cols-1 gap-4 mt-6 sm:grid-cols-2">
        <div><dt class="text-muted">سطح</dt><dd>{{ levelNames[course.level] || course.level }}</dd></div>
        <div><dt class="text-muted">مدت</dt><dd>{{ course.duration_hours == null ? 'اعلام نشده' : course.duration_hours.toLocaleString('fa-IR') + ' ساعت' }}</dd></div>
        <div><dt class="text-muted">شهریه</dt><dd>{{ course.starting_price == null ? 'اعلام نشده' : course.starting_price.toLocaleString('fa-IR') + ' تومان' }}</dd></div>
        <div><dt class="text-muted">ثبت‌نام</dt><dd>{{ course.registration_open ? 'جلسه قابل ثبت‌نام وجود دارد؛ برای هماهنگی تماس بگیرید' : 'زمان ثبت‌نام هنوز اعلام نشده است' }}</dd></div>
      </dl>
      <div v-if="course.syllabus?.length" class="mt-6"><h2 class="font-bold">سرفصل‌ها</h2><ul class="list-disc ps-6"><li v-for="(item,i) in course.syllabus" :key="i">{{ item }}</li></ul></div>
      <div class="mt-6 flex flex-wrap gap-3">
        <UButton v-if="canRegister" :to="{ hash: '#course-registration' }">درخواست ثبت‌نام</UButton>
        <UButton to="/contactUs" variant="outline">ارتباط با منشور پلاس</UButton>
      </div>
    </UCard>
    <RegistrationForm v-if="canRegister && course && !error && status !== 'pending'" :key="course.id" :course="course" />
  </UContainer>
</template>
