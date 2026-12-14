<script setup lang="ts">
type Session = {id:string;created_at:string;expires_at:string;current:boolean}
const {logoutAll, fetchUser} = useAuth()
const sessions = ref<Session[]>([])
const loading = ref(false)
const loaded = ref(false)
const busy = ref(false)
const error = ref('')
const confirmation = ref<string | null>(null)
function formatDate(value:string) {
  const date = new Date(/(?:Z|[+-]\d\d:\d\d)$/i.test(value) ? value : value+'Z')
  return Number.isNaN(date.getTime()) ? 'نامشخص' : new Intl.DateTimeFormat('fa-IR',{dateStyle:'medium',timeStyle:'short'}).format(date)
}
async function load() {
  if (loading.value) return
  loading.value = true
  error.value = ''
  try {
    const data = await $fetch<{items:Session[]}>('/api/auth/sessions',{retry:0})
    sessions.value = data.items
    loaded.value = true
  } catch { error.value = 'دریافت نشست‌ها ناموفق بود. دوباره تلاش کنید.' }
  finally { loading.value = false }
}
async function confirmAction() {
  const target = confirmation.value
  if (!target || busy.value) return
  busy.value = true
  error.value = ''
  try {
    if (target === 'all') {
      await logoutAll()
      await navigateTo('/auth/login')
    } else {
      await $fetch('/api/auth/sessions/'+encodeURIComponent(target),{method:'DELETE',retry:0})
      await load()
      if (!await fetchUser(true)) await navigateTo('/auth/login')
    }
    confirmation.value = null
  } catch { error.value = 'عملیات انجام نشد یا نتیجه آن مشخص نیست. وضعیت نشست‌ها را دوباره بررسی کنید.' }
  finally { busy.value = false }
}
onMounted(load)
</script>
<template>
  <UPageCard title="نشست‌های فعال" description="ورودهای فعال حساب خود را بررسی و در صورت نیاز لغو کنید.">
    <p v-if="loading" role="status" class="text-muted">در حال دریافت نشست‌ها...</p>
    <p v-if="error" role="alert" class="text-error text-sm">{{ error }}</p>
    <UButton variant="outline" :disabled="loading || busy" icon="i-lucide-refresh-cw" @click="load">به‌روزرسانی</UButton>
    <p v-if="loaded && !sessions.length && !loading" class="text-muted">نشستی یافت نشد.</p>
    <ul class="mt-4 space-y-3">
      <li v-for="session in sessions" :key="session.id" class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-default p-3">
        <div class="space-y-1">
          <UBadge v-if="session.current" color="success">نشست فعلی</UBadge>
          <p>شروع: {{ formatDate(session.created_at) }}</p>
          <p class="text-muted text-sm">انقضا: {{ formatDate(session.expires_at) }}</p>
        </div>
        <UButton v-if="!session.current" color="error" variant="outline" :disabled="busy || loading" @click="confirmation=session.id">لغو نشست</UButton>
      </li>
    </ul>
    <UButton v-if="loaded && sessions.length" class="mt-4" color="error" variant="soft" :disabled="busy || loading" @click="confirmation='all'">خروج از همه نشست‌ها</UButton>
    <div v-if="confirmation" role="group" aria-label="تأیید خروج" class="mt-4 space-y-3 rounded-lg border border-default p-4">
      <p>{{ confirmation === 'all' ? 'با این عملیات از همه نشست‌ها، از جمله نشست فعلی، خارج می‌شوید.' : 'آیا از لغو این نشست مطمئن هستید؟' }}</p>
      <div class="flex flex-wrap gap-2">
        <UButton color="error" :loading="busy" :disabled="busy" @click="confirmAction">تأیید</UButton>
        <UButton color="neutral" variant="outline" :disabled="busy" @click="confirmation=null">انصراف</UButton>
      </div>
    </div>
  </UPageCard>
</template>
