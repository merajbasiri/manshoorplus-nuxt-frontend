<script setup lang="ts">
import * as z from 'zod'
import type { AuthFormField, FormSubmitEvent, FormErrorEvent } from '@nuxt/ui'

definePageMeta({ layout: 'auth' })
useHead({ title: 'ثبت‌نام' })

const toast = useToast()
const { register, fetchUser } = useAuth()
const submitting = ref(false)

const schema = z.object({
  full_name: z.string().trim().min(2, 'نام باید حداقل دو کاراکتر باشد').max(100),
  email: z.email('ایمیل نامعتبر است'),
  password: z.string().min(8, 'رمز عبور باید حداقل ۸ کاراکتر باشد').max(128),
  confirmPassword: z.string().min(1, 'تکرار رمز عبور الزامی است'),
}).refine(data => data.password === data.confirmPassword, {path:['confirmPassword'],message:'رمزهای عبور یکسان نیستند'})
type Schema = z.output<typeof schema>

const fields: AuthFormField[] = [
  
  { name: 'full_name', type: 'text', label: 'نام و نام خانوادگی', placeholder: 'نام و نام خانوادگی', required: true, icon: 'i-lucide-user' },
  { name: 'email', type: 'email', label: 'ایمیل', placeholder: 'example@email.com', required: true, icon: 'i-lucide-mail' },
  { name: 'password', type: 'password', label: 'رمز عبور', placeholder: 'حداقل ۸ کاراکتر', required: true, icon: 'i-lucide-lock' },
  { name:'confirmPassword',type:'password',label:'تکرار رمز عبور',required:true,icon:'i-lucide-lock' },
]

async function onSubmit(event: FormSubmitEvent<Schema>) {
  if (submitting.value) return
  submitting.value = true
  try {
    const {full_name,email,password} = event.data
    await register({full_name,email,password})
    toast.add({ title: 'ثبت‌نام موفق', description: 'حساب شما ساخته شد.', color: 'success' })
    await navigateTo('/account')
  } catch (error) {
    toast.add({ title: 'خطا در ثبت‌نام', description: authErrorMessage(error), color: 'error' })
  } finally {
    submitting.value = false
  }
}

function onError(event: FormErrorEvent) {
  if (import.meta.client && event.errors?.[0]?.id) {
    document.getElementById(event.errors[0].id)?.focus()
  }
}

onMounted(async () => {
  try { if (await fetchUser()) await navigateTo('/account') }
  catch { toast.add({title:'ارتباط با سرویس احراز هویت برقرار نشد',color:'warning'}) }
})
</script>

<template>
  <section dir="rtl" class="grid min-h-svh grid-cols-1 lg:grid-cols-2">
    <div class="flex items-center justify-center px-4 py-12 sm:px-8">
      <UPageCard class="w-full max-w-md" :ui="{ root: 'bg-elevated' }">
        <UAuthForm
          :schema="schema"
          :fields="fields"
          :loading="submitting"
          :submit="{ label: 'ایجاد حساب کاربری', block: true }"
          title="ساخت حساب در منشور پلاس"
          icon="i-lucide-user-plus"
          @submit="onSubmit"
          @error="onError"
        >
          <template #leading>
            <img src="/images/logo.png" alt="لوگوی منشور پلاس" class="mx-auto size-22 rounded-full object-cover" />
          </template>
          <template #description>
            قبلاً ثبت‌نام کرده‌اید؟
            <ULink to="/auth/login" class="font-medium text-secondary">ورود به حساب</ULink>
          </template>
        </UAuthForm>
      </UPageCard>
    </div>
    <div class="relative hidden overflow-hidden bg-inverted lg:flex lg:items-center lg:justify-center">
      <img src="/images/about/hero-robot.jpg" alt="" aria-hidden="true" class="absolute inset-0 h-full w-full object-cover opacity-40" />
      <div class="absolute inset-0 bg-gradient-to-t from-inverted via-inverted/70 to-transparent" aria-hidden="true" />
      <div class="relative z-10 max-w-md p-10 text-inverted">
        <h2 class="text-4xl font-extrabold leading-snug">به خانواده منشور پلاس بپیوندید</h2>
        <p class="mt-4 leading-relaxed text-inverted/75">از اینجا مسیر یادگیری مهارت‌های آینده شروع می‌شود.</p>
      </div>
    </div>
  </section>
</template>
