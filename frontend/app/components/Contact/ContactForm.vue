<script setup lang="ts">
import { reactive, ref } from 'vue'
import type { FormSubmitEvent } from '@nuxt/ui'

const subjects = [
  { label: 'درخواست پشتیبانی', value: 'support' },
  { label: 'مشاوره و همکاری', value: 'consulting' },
  { label: 'گزارش مشکل فنی', value: 'technical' },
  { label: 'سایر موارد', value: 'other' },
]

interface ContactForm {
  fullName: string
  email: string
  phone: string
  subject: string
  message: string
}

const state = reactive<ContactForm>({
  fullName: '',
  email: '',
  phone: '',
  subject: 'support',
  message: '',
})

const loading = ref(false)
const successMessage = ref('')

async function onSubmit(_event: FormSubmitEvent<ContactForm>) {
  loading.value = true
  successMessage.value = ''

  try {
    // TODO: ارسال اطلاعات به API پروژه
    // await $fetch('/api/contact', {
    //   method: 'POST',
    //   body: state,
    // })

    successMessage.value = 'ارسال آنلاین هنوز فعال نیست؛ لطفاً از روش‌های تماس مستقیم استفاده کنید.'
  } catch {
    successMessage.value = 'ارسال پیام با خطا مواجه شد.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section
    dir="rtl"
    class="min-h-screen bg-default px-4 py-8 text-default sm:px-6 lg:px-10 lg:py-12"
  >
    <div
      class="mx-auto grid max-w-7xl grid-cols-1 gap-2 overflow-hidden   bg-transparent lg:min-h-screen lg:grid-cols-2"
    >
      <!-- تصویر -->
      <div
        data-aos="fade-up"
        class="relative min-h-full overflow-hidden rounded-3xl sm:min-h-[440px] lg:min-h-full"
      >
        <img
          src="/images/contactus/main.jpg"
          alt="تصویری از فضای کاری هوشمند"
          class="absolute inset-0 h-full w-full object-cover"
        >

        <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-black/10 to-black/10" />

        <div class="absolute inset-x-6 bottom-6 sm:inset-x-8 sm:bottom-8">
          <span
            class="mb-3 inline-flex rounded-full border border-white/20 bg-black/30 px-3 py-1.5 text-xs text-white/90 backdrop-blur-md"
          >
            ارتباط با ما
          </span>

          <h2 class="max-w-md text-2xl font-semibold leading-relaxed sm:text-3xl">
            ایده‌هایت را با ما به واقعیت تبدیل کن
          </h2>

          <p class="mt-2 max-w-md text-sm leading-7 text-white/75">
            برای شروع یک همکاری تازه، دریافت مشاوره یا پاسخ به پرسش‌هایت،
            در کنار تو هستیم.
          </p>
        </div>
      </div>

      <!-- فرم تماس -->
      <div
        id="form"
        data-aos="fade-up"
        data-aos-delay="100"
        class="flex flex-col justify-center p-5 sm:p-8 lg:p-6 xl:p-8"
      >
        <div class="mb-8">

          <h1 class="text-3xl font-bold tracking-tight sm:text-4xl lg:text-5xl">
            با ما در <span class="text-secondary">ارتباط</span> باش
          </h1>

          <p class="mt-4 max-w-lg text-sm leading-7 text-muted sm:text-base">
            اگر سؤالی داری یا به راهنمایی بیشتری نیاز داری، فرم زیر را
            تکمیل کن. در اولین فرصت با تو ارتباط می‌گیریم.
          </p>
        </div>

        <UForm
          :state="state"
          class="space-y-5"
          @submit="onSubmit"
        >
          <!-- نام و ایمیل -->
          <div class="grid grid-cols-1 gap-5 sm:grid-cols-2">
            <UFormField label="نام و نام خانوادگی" name="fullName" required>
              <UInput
                v-model="state.fullName"
                placeholder="مثلاً علی محمدی"
                size="xl"
                class="w-full"
              />
            </UFormField>

            <UFormField label="آدرس ایمیل" name="email" required>
              <UInput
                v-model="state.email"
                type="email"
                dir="ltr"
                placeholder="example@email.com"
                size="xl"
                class="w-full"
              />
            </UFormField>
          </div>

          <!-- شماره تماس -->
          <UFormField label="شماره تماس" name="phone" required>
            <UInput
              v-model="state.phone"
              type="tel"
              dir="ltr"
              placeholder="0912 345 6789"
              size="xl"
              class="w-full"
            />
          </UFormField>

          <!-- موضوع -->
          <UFormField label="موضوع پیام" name="subject" required>
            <USelect
              v-model="state.subject"
              :items="subjects"
              value-key="value"
              size="xl"
              class="w-full"
            />
          </UFormField>

          <!-- متن پیام -->
          <UFormField label="متن پیام" name="message" required>
            <UTextarea
              v-model="state.message"
              placeholder="پیامت را اینجا بنویس..."
              :rows="4"
              autoresize
              class="w-full"
            />
          </UFormField>

          <div class="flex flex-col items-start gap-4 pt-1">
            <UButton
              type="submit"
              size="xl"
              color="primary"
              :loading="loading"
              class="rounded-full px-7 font-semibold"
              trailing-icon="i-lucide-arrow-left"
            >
              ارسال پیام
            </UButton>

            <p
              v-if="successMessage"
              role="status"
              class="text-sm text-gray-300"
            >
              {{ successMessage }}
            </p>
          </div>
        </UForm>
      </div>
    </div>
  </section>
</template>
