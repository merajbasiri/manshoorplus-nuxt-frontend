<script setup lang="ts">
import { normalizeContact, contactReceipt } from '~~/shared/contact-form.mjs'
import { registrationEnabled } from '~~/shared/course-registration.mjs'
const config = useRuntimeConfig()
const enabled = computed(() => registrationEnabled(config.public.contactFormEnabled))
const subjects = [
  { label: 'درخواست پشتیبانی', value: 'support' },
  { label: 'مشاوره و همکاری', value: 'consulting' },
  { label: 'گزارش مشکل فنی', value: 'technical' },
  { label: 'سایر موارد', value: 'other' },
]
const state = reactive({fullName:'',email:'',phone:'',subject:'support',message:'',consent:false})
const loading = ref(false)
const receipt = ref<{id:string} | null>(null)
const feedback = ref('')
let lastAttempt: {body:string;key:string} | undefined
async function onSubmit() {
  if (!enabled.value || loading.value || receipt.value) return
  feedback.value = ''
  const payload = normalizeContact({full_name:state.fullName,email:state.email,phone:state.phone,subject:state.subject,message:state.message,consent:state.consent})
  if (!payload) { feedback.value = 'نام، شماره موبایل، متن پیام (حداقل ۱۰ کاراکتر)، ایمیل اختیاری و رضایت تماس را بررسی کنید.'; return }
  if (!globalThis.crypto?.randomUUID) { feedback.value = 'برای ارسال پیام از HTTPS استفاده کنید.'; return }
  const body = JSON.stringify(payload)
  if (lastAttempt?.body !== body) lastAttempt = {body,key:globalThis.crypto.randomUUID()}
  loading.value = true
  try {
    const data = await $fetch('/api/contact',{method:'POST',body:payload,headers:{'Idempotency-Key':lastAttempt.key},retry:0})
    const valid = contactReceipt(data)
    if (!valid) throw new Error('Invalid receipt')
    receipt.value = valid
    lastAttempt = undefined
    Object.assign(state,{fullName:'',email:'',phone:'',subject:'support',message:'',consent:false})
  } catch (e) {
    const error = e as {statusCode?:number;status?:number}
    const code = error.statusCode ?? error.status
    feedback.value = code === 429 ? 'تعداد پیام‌ها زیاد است؛ بعداً تلاش کنید.' : code === 422 || code === 400 ? 'اطلاعات فرم معتبر نیست.' : code === 409 ? 'درخواست با پیام قبلی تداخل دارد.' : 'نتیجه ارسال مشخص نیست؛ برای تلاش دوباره همین اطلاعات را ارسال کنید.'
  } finally { loading.value = false }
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
        class="relative min-h-[300px] overflow-hidden rounded-3xl sm:min-h-[440px] lg:min-h-full"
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

        <p v-if="!enabled" role="status" class="text-muted">ارسال آنلاین هنوز فعال نیست. اطلاعات تماس پس از تأیید مرکز اعلام خواهد شد.</p>
        <div v-else-if="receipt" role="status" class="space-y-3"><p class="font-bold text-success">پیام شما ثبت شد.</p><p>کد پیگیری:</p><code dir="ltr" class="block break-all">{{ receipt.id }}</code></div>
        <UForm v-else
          :state="state"
          class="space-y-5"
          @submit="onSubmit"
        >
          <!-- نام و ایمیل -->
          <div class="grid grid-cols-1 gap-5 sm:grid-cols-2">
            <UFormField label="نام و نام خانوادگی" name="fullName" required>
              <UInput
                v-model="state.fullName"
                :disabled="loading" required minlength="2" maxlength="100" autocomplete="name"
                placeholder="مثلاً علی محمدی"
                size="xl"
                class="w-full"
              />
            </UFormField>

            <UFormField label="آدرس ایمیل (اختیاری)" name="email">
              <UInput
                v-model="state.email"
                :disabled="loading" maxlength="254" autocomplete="email"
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
              :disabled="loading" required maxlength="20" autocomplete="tel"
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
              :disabled="loading"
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
              :disabled="loading" required minlength="10" maxlength="2000"
              placeholder="پیامت را اینجا بنویس..."
              :rows="4"
              autoresize
              class="w-full"
            />
          </UFormField>

          <label class="flex items-start gap-2 text-sm"><input v-model="state.consent" type="checkbox" required :disabled="loading" /> رضایت دارم اطلاعات این فرم برای پاسخ به پیام و تماس پشتیبانی استفاده شود.</label>
          <div class="flex flex-col items-start gap-4 pt-1">
            <UButton
              type="submit"
              size="xl"
              color="primary"
              :loading="loading" :disabled="loading"
              class="rounded-full px-7 font-semibold"
              trailing-icon="i-lucide-arrow-left"
            >
              ارسال پیام
            </UButton>

            <p
              v-if="feedback"
              role="alert"
              class="text-sm text-error"
            >
              {{ feedback }}
            </p>
          </div>
        </UForm>
      </div>
    </div>
  </section>
</template>
