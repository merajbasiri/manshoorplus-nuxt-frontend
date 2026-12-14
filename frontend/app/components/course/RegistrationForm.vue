<script setup lang="ts">
import type { CourseItem } from '~/composables/useCatalog'
import type { RegistrationMode, RegistrationReceipt } from '~~/shared/course-registration.mjs'
import { normalizeRegistration, registrationReceipt } from '~~/shared/course-registration.mjs'
const props = defineProps<{ course: CourseItem }>()
const form = reactive({ full_name: '', phone: '', preferred_mode: 'in_person' as RegistrationMode, session_id: '', city: '', message: '', consent: false })
const sessions = computed(() => (props.course.sessions || []).filter(s => s.course_id === props.course.id && s.is_active && s.registration_open && s.remaining_capacity > 0))
const selected = computed(() => sessions.value.find(s => s.id === form.session_id))
watch(selected, s => { if (s) form.preferred_mode = s.mode; else if (form.session_id) form.session_id = '' })
const pending = ref(false)
const receipt = ref<RegistrationReceipt | null>(null)
const feedback = ref('')
// Retain the same key for an identical normalized request when the outcome is uncertain.
let lastAttempt: { body: string; key: string } | undefined
const modeName = (mode: RegistrationMode) => mode === 'online' ? 'آنلاین' : 'حضوری'
function sessionLabel(s: NonNullable<CourseItem['sessions']>[number]) {
  const date = new Date(s.start_date + 'T00:00:00Z')
  const label = Number.isNaN(date.getTime()) ? s.start_date : new Intl.DateTimeFormat('fa-IR', { calendar: 'persian', timeZone: 'UTC', dateStyle: 'medium' }).format(date)
  return [modeName(s.mode), s.city, label, s.schedule, s.price.toLocaleString('fa-IR') + ' تومان'].filter(Boolean).join(' — ')
}
async function submit() {
  if (pending.value || receipt.value) return
  feedback.value = ''
  const payload = normalizeRegistration({
    full_name: form.full_name, phone: form.phone, course_id: props.course.id,
    session_id: selected.value?.id ?? null,
    preferred_mode: selected.value?.mode ?? form.preferred_mode,
    city: selected.value ? selected.value.city : form.city, message: form.message, consent: form.consent,
  })
  if (!payload) { feedback.value = 'نام، شماره موبایل معتبر (۰۹ و ۱۱ رقم)، شیوه برگزاری و رضایت تماس را بررسی کنید.'; return }
  if (!globalThis.crypto?.randomUUID) { feedback.value = 'برای ارسال امن درخواست از اتصال HTTPS استفاده کنید.'; return }
  const body = JSON.stringify(payload)
  if (lastAttempt?.body !== body) lastAttempt = { body, key: globalThis.crypto.randomUUID() }
  pending.value = true
  try {
    const response = await $fetch<RegistrationReceipt>('/api/registrations', { method: 'POST', body: payload, headers: { 'Idempotency-Key': lastAttempt.key }, retry: 0 })
    const valid = registrationReceipt(response)
    if (!valid) throw new Error('Invalid receipt')
    receipt.value = valid
    lastAttempt = undefined
    Object.assign(form, { full_name: '', phone: '', city: '', message: '', consent: false })
  } catch (e) {
    const err = e as { statusCode?: number; status?: number }
    const code = err.statusCode ?? err.status
    feedback.value = code === 409 ? 'درخواست مشابهی ثبت شده یا با درخواست قبلی تداخل دارد. برای پیگیری با پشتیبانی تماس بگیرید.'
      : code === 429 ? 'تعداد درخواست‌ها زیاد است. بعداً دوباره تلاش کنید.'
      : code === 404 || code === 400 || code === 422 ? 'اطلاعات یا نوبت انتخابی معتبر نیست؛ اطلاعات دوره را بررسی کنید.'
      : 'نتیجه ارسال مشخص نیست. در صورت تلاش دوباره، همین اطلاعات را بدون تغییر ارسال کنید.'
  } finally { pending.value = false }
}
</script>

<template>
  <section id="course-registration" aria-labelledby="registration-title" class="rounded-2xl border border-default bg-default p-4 sm:p-6">
    <h2 id="registration-title" class="text-xl font-bold">درخواست ثبت‌نام دوره</h2>
    <p class="mt-2 text-sm leading-7 text-muted">ثبت درخواست رایگان است و به معنی رزرو قطعی ظرفیت، پرداخت یا تأیید شماره موبایل نیست. برای هماهنگی نهایی، پشتیبانی با شما تماس می‌گیرد.</p>
    <div v-if="receipt" role="status" class="mt-4 space-y-3">
      <p class="font-bold text-success">درخواست شما ثبت شده است.</p>
      <p class="text-sm">کد پیگیری درخواست:</p>
      <code class="block break-all text-sm" dir="ltr">{{ receipt.id }}</code>
      <UButton to="/contactUs" variant="outline">ارتباط با پشتیبانی</UButton>
    </div>
    <form v-else class="mt-5 space-y-4" @submit.prevent="submit">
      <fieldset :disabled="pending" class="grid min-w-0 grid-cols-1 gap-4 sm:grid-cols-2">
        <label class="min-w-0 text-sm">نام و نام خانوادگی
          <UInput v-model="form.full_name" required minlength="2" maxlength="100" autocomplete="name" aria-label="نام و نام خانوادگی" class="mt-2 w-full" />
        </label>
        <label class="min-w-0 text-sm">شماره موبایل
          <UInput v-model="form.phone" required type="tel" inputmode="tel" maxlength="20" autocomplete="tel" aria-label="شماره موبایل" dir="ltr" placeholder="09xxxxxxxxx" class="mt-2 w-full" />
        </label>
        <label class="min-w-0 text-sm sm:col-span-2">نوبت دوره (اختیاری)
          <select v-model="form.session_id" aria-label="نوبت دوره" class="mt-2 block w-full rounded-md border border-default bg-default p-2 text-sm">
            <option value="">هماهنگی نوبت با پشتیبانی</option>
            <option v-for="session in sessions" :key="session.id" :value="session.id">{{ sessionLabel(session) }}</option>
          </select>
        </label>
        <p v-if="!sessions.length" class="text-xs text-muted sm:col-span-2">فعلاً نوبت قابل انتخاب اعلام نشده است؛ می‌توانید درخواست هماهنگی ثبت کنید.</p>
        <label class="min-w-0 text-sm">شیوه برگزاری پیشنهادی
          <select v-model="form.preferred_mode" :disabled="!!selected" aria-label="شیوه برگزاری" class="mt-2 block w-full rounded-md border border-default bg-default p-2 text-sm">
            <option value="in_person">حضوری</option><option value="online">آنلاین</option>
          </select>
        </label>
        <label v-if="!selected" class="min-w-0 text-sm">شهر (اختیاری)
          <UInput v-model="form.city" maxlength="100" aria-label="شهر" class="mt-2 w-full" />
        </label>
        <label class="min-w-0 text-sm sm:col-span-2">توضیحات (اختیاری)
          <UTextarea v-model="form.message" maxlength="1500" :rows="3" aria-label="توضیحات" class="mt-2 w-full" />
        </label>
        <label class="flex items-start gap-2 text-sm leading-7 sm:col-span-2">
          <input v-model="form.consent" type="checkbox" required class="mt-2" />
          <span>رضایت دارم اطلاعات این فرم برای هماهنگی دوره و تماس پشتیبانی منشور پلاس استفاده شود.</span>
        </label>
      </fieldset>
      <p v-if="feedback" role="alert" class="text-sm leading-7 text-error">{{ feedback }}</p>
      <UButton type="submit" :loading="pending" :disabled="pending" icon="i-lucide-send">ارسال درخواست ثبت‌نام</UButton>
    </form>
  </section>
</template>
