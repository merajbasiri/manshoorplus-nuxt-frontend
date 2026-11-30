<script setup lang="ts">
import type { DetailResponse } from '~/composables/useCatalog'
useHead({ title: 'دستیار دوره‌ها' })
type ChatResult = { answer: string; mode: string; sources: { slug: string; title: string }[] }
const question = ref(''); const busy = ref(false); const error = ref(false); const result = ref<ChatResult | null>(null)
async function ask() {
  if (busy.value || question.value.trim().length < 3) return
  busy.value = true; error.value = false; result.value = null
  try { result.value = (await $fetch<DetailResponse<ChatResult>>('/api/catalog/chat', { method: 'POST', body: { question: question.value.trim() } })).data }
  catch { error.value = true } finally { busy.value = false }
}
</script>
<template>
  <UContainer class="py-12" dir="rtl"><UCard class="mx-auto max-w-3xl">
    <h1 class="text-2xl font-bold">دستیار دوره‌های منشور پلاس</h1><p class="mt-3 text-muted">پاسخ بر اساس اطلاعات ثبت‌شده دوره‌ها؛ اطلاعات شخصی ارسال نکنید.</p>
    <form class="mt-6 space-y-3" @submit.prevent="ask"><UTextarea v-model="question" class="w-full" maxlength="300" :rows="3" placeholder="درباره دوره‌ها بپرسید" aria-label="پرسش" /><UButton type="submit" :loading="busy" :disabled="question.trim().length < 3">ارسال سؤال</UButton></form>
    <p v-if="error" class="mt-4 text-error" role="alert">دریافت پاسخ ناموفق بود.</p>
    <div v-if="result" class="mt-6 space-y-4" aria-live="polite"><p class="whitespace-pre-wrap leading-8">{{ result.answer }}</p><p class="text-sm text-muted">{{ result.mode === 'rag_llm' ? 'پاسخ مدل زبانی با منابع بازیابی‌شده' : 'پاسخ بازیابی‌شده از کاتالوگ' }}</p><div class="flex flex-wrap gap-2"><UButton v-for="s in result.sources.filter(s => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s.slug))" :key="s.slug" :to="'/courses/' + s.slug" variant="soft">{{ s.title }}</UButton></div></div>
  </UCard></UContainer>
</template>
