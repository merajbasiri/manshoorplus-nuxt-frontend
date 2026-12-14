<script setup lang="ts">
definePageMeta({ middleware: 'auth' })
useHead({ title: 'حساب کاربری' })

import { registrationEnabled } from '~~/shared/course-registration.mjs'
import AccountSessions from '~/components/account/AccountSessions.vue'
const config = useRuntimeConfig()
const sessionsEnabled = computed(() => registrationEnabled(config.public.authSessionsEnabled))
const { user, logout } = useAuth()
const toast = useToast()
const signingOut = ref(false)

async function signOut() {
  if (signingOut.value) return
  signingOut.value = true
  try {
    await logout()
    toast.add({ title: 'از حساب خارج شدید', color: 'success' })
    await navigateTo('/auth/login')
  } catch {
    toast.add({ title: 'خروج انجام نشد؛ دوباره تلاش کنید', color: 'error' })
  } finally {
    signingOut.value = false
  }
}
</script>

<template>
  <main dir="rtl" class="mx-auto w-full max-w-3xl px-4 py-14 sm:px-6">
    <UPageCard title="حساب کاربری من" description="اطلاعات حساب شما در منشور پلاس">
      <div v-if="user" class="space-y-5">
        <div class="flex items-center gap-3">
          <div class="flex size-12 items-center justify-center rounded-full bg-primary/15">
            <UIcon name="i-lucide-user-round" class="size-6 text-primary" />
          </div>
          <div>
            <p class="font-bold text-highlighted">{{ user.full_name }}</p>
            <p class="text-sm text-muted" dir="ltr">{{ user.email }}</p>
          </div>
        </div>
        <UButton color="error" icon="i-lucide-log-out" :loading="signingOut" @click="signOut">خروج از حساب</UButton>
      </div>
    </UPageCard>
    <AccountSessions v-if="user && sessionsEnabled" class="mt-6" />
  </main>
</template>
