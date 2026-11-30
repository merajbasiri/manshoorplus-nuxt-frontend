<script setup lang="ts">
import * as z from "zod";
import type { FormSubmitEvent, FormErrorEvent, AuthFormField } from "@nuxt/ui";

/**
 * Login page — صفحه ورود (فقط مهمان‌ها)
 *
 * Layout: full-screen grid split into two columns on lg+:
 *   - Start (right in RTL): the login form, vertically centered.
 *   - End (left in RTL): brand panel with image + copy.
 * The section spans exactly one screen (h-svh with min-h fallback),
 * no page scroll on desktop.
 */

definePageMeta({
//  middleware: "guest",
  layout: "auth"
});

const { login, fetchUser } = useAuth();
const submitting = ref(false);
const toast = useToast();
const route = useRoute();
const router = useRouter();

// ─── Validation Schema ─────────────────────────────────────
const schema = z.object({
  email: z.email("ایمیل نامعتبر است"),
  password: z
    .string("رمز عبور الزامی است")
    .min(8, "رمز عبور باید حداقل ۸ کاراکتر باشد"),
});

type Schema = z.output<typeof schema>;

// ─── Form Fields ───────────────────────────────────────────
const fields: AuthFormField[] = [
  {
    name: "email",
    type: "email",
    label: "ایمیل",
    placeholder: "example@email.com",
    required: true,
    icon: "i-lucide-mail",
  },
  {
    name: "password",
    type: "password",
    label: "رمز عبور",
    placeholder: "رمز عبور خود را وارد کنید",
    required: true,
    icon: "i-lucide-lock",
  },
];

// ─── Brand panel highlights (shown beside the form on lg+) ──
const highlights = [
  { icon: "i-lucide-graduation-cap", text: "دوره‌های پروژه‌محور با منتورهای حرفه‌ای" },
  { icon: "i-lucide-gamepad-2", text: "یادگیری بازی‌گونه و ماموریت‌محور" },
  { icon: "i-lucide-users", text: "همراهی تیم پشتیبانی در تمام مسیر" },
];

// ─── Submit Handler ────────────────────────────────────────
async function onSubmit(payload: FormSubmitEvent<Schema>) {
  if (submitting.value) return;
  submitting.value = true;
  try {
    await login(payload.data);
    toast.add({ title: "ورود موفق", description: "خوش آمدید!", color: "success" });
    const requested = route.query.redirect;
    const redirect = typeof requested === 'string' && requested.startsWith('/')
      && !requested.startsWith('//') && !requested.startsWith('/\\')
      && !requested.startsWith('/auth/') ? requested : '/account';
    await navigateTo(redirect);
  } catch (error) {
    toast.add({ title: "خطا در ورود", description: authErrorMessage(error), color: "error" });
  } finally {
    submitting.value = false;
  }
}

onMounted(async () => {
  if (await fetchUser()) await navigateTo('/account');
});
// -----------------eror handeling----------------
async function onError(event: FormErrorEvent) {
  if (event?.errors?.[0]?.id) {
    const element = document.getElementById(event.errors[0].id);
    element?.focus();
    element?.scrollIntoView({ behavior: "smooth", block: "center" });
  }
}

useHead({
  title: "ورود",
});
</script>

<template>
  <section
    dir="rtl"
    class="grid min-h-svh grid-cols-1 items-stretch lg:grid-cols-2"
  >
    <!-- ═══════════════════════════════════════════════════════
         Column 1 (start = right in RTL): the form
         ═══════════════════════════════════════════════════════ -->
    <div class="flex items-center justify-center px-4 py-10 sm:px-8 lg:py-8">
      <UPageCard class="w-full max-w-md" :ui="{ root: 'bg-elevated' }">
        <UAuthForm
          :schema="schema"
          @submit="onSubmit"
          @error="onError"
          :loading="submitting"
          :submit="{ label: 'ورود به حساب', block: true }"
          :fields="fields"
          title="ورود به حساب کاربری"
          icon="i-lucide-log-in"
        >
          <template #leading>
            <img
              src="/images/logo.png"
              alt="لوگوی منشور پلاس"
              icon="i-lucide-user"
              icon-class="size-8 opacity-40"
              class="size-22 rounded-full object-cover mx-auto"
            />
          </template>
          <template #description>
            حساب ندارید؟
            <ULink to="/auth/register" class="text-secondary font-medium">ثبت‌نام</ULink>
          </template>
        </UAuthForm>
      </UPageCard>
    </div>

    <!-- ═══════════════════════════════════════════════════════
         Column 2 (end = left in RTL): brand panel (lg+ only)
         ═══════════════════════════════════════════════════════ -->
    <div
      class="relative hidden overflow-hidden bg-inverted lg:flex lg:items-center lg:justify-center"
    >
      <!-- Full-bleed image -->
      <img
        src="/images/about/hero-robot.jpg"
        alt=""
        aria-hidden="true"
        class="absolute inset-0 h-full w-full object-cover opacity-40"
      />
      <!-- Legibility gradient -->
      <div
        class="absolute inset-0 bg-gradient-to-t from-inverted via-inverted/60 to-transparent"
        aria-hidden="true"
      />

      <div class="relative z-10 max-w-md p-10 text-inverted">
        <h2 class="text-3xl font-extrabold leading-snug lg:text-4xl">
         به منشور پلاس خوش آمدید
        </h2>
        <p class="mt-4 leading-relaxed text-inverted/75">
          ورود به منشور پلاس ؛ جایی که یادگیری مثل یک بازی مرحله‌به‌مرحله
          پیش می‌رود و هر قدم به یک مهارت واقعی نزدیک‌ترت می‌کند.
        </p>

        <ul class="mt-8 space-y-4">
          <li
            v-for="highlight in highlights"
            :key="highlight.text"
            class="flex items-center gap-3"
          >
            <span
              class="flex size-9 shrink-0 items-center justify-center rounded-lg bg-primary/20 text-primary ring-1 ring-primary/30"
            >
              <UIcon :name="highlight.icon" class="size-5" />
            </span>
            <span class="text-sm text-inverted/90">{{ highlight.text }}</span>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>
