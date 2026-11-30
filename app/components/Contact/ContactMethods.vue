<script setup lang="ts">
import { computed } from 'vue'

type ContactMethod = {
  title: string
  description: string
  action: string
  icon: string
  href: string
}

const contactMethods: ContactMethod[] = [
  {
    title: 'ارسال ایمیل',
    description:
      'برای دریافت اطلاعات بیشتر، مطرح کردن پیشنهادها یا شروع یک همکاری جدید، برای ما ایمیل بفرست.',
    action: 'ارسال ایمیل',
    icon: 'i-lucide-mail',
    href: 'mailto:contact@example.com',
  },
  {
    title: 'تماس تلفنی',
    description:
      'اگر ترجیح می‌دهی مستقیم صحبت کنیم، از طریق شماره تماس زیر با تیم ما در ارتباط باش.',
    action: '۰۲۱-۱۲۳۴۵۶۷۸',
    icon: 'i-lucide-phone',
    href: 'tel:+982112345678',
  },
  {
    title: 'گفت‌وگوی آنلاین',
    description:
      'برای دریافت راهنمایی سریع‌تر، پرسش‌هایت را با ما مطرح کن تا در مسیر درست راهنمایی‌ات کنیم.',
    action: 'شروع گفت‌وگو',
    icon: 'i-lucide-message-circle',
    href: 'mailto:contact@example.com?subject=گفتگوی%20آنلاین',
  },
]

const heading = 'راه‌های ارتباط با ما'
const description =
  'برای ارتباط با تیم ما، یکی از روش‌های زیر را انتخاب کن. خوشحال می‌شویم صدایت را بشنویم و همراهت باشیم.'

const mailHref = computed(
  () => contactMethods.find(method => method.icon === 'i-lucide-mail')?.href ?? '#form',
)
</script>

<template>
  <section
    dir="rtl"
    aria-labelledby="contact-methods-title"
    class="bg-default px-4 py-16 text-default sm:px-6 lg:px-10 lg:py-20"
  >
    <div class="mx-auto max-w-7xl">
      <!-- Header -->
      <div
        class="mb-8 flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between"
      >
        <div data-aos="fade-up" class="max-w-2xl">
          <h2
            id="contact-methods-title"
            class="text-2xl font-semibold tracking-tight sm:text-3xl lg:text-4xl"
          >
            {{ heading }}
          </h2>

          <p class="mt-4 max-w-xl text-sm leading-7 text-muted sm:text-base">
            {{ description }}
          </p>
        </div>

        <UButton
          :to="mailHref"
          data-aos="fade-up"
          data-aos-delay="100"
          color="secondary"
          variant="solid"
          size="lg"
          trailing-icon="i-lucide-arrow-left"
          class="w-fit rounded-full px-6"
        >
          ارسال پیام
        </UButton>
      </div>

      <!-- Contact Cards -->
      <div class="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="(method, index) in contactMethods"
          :key="method.title"
          data-aos="fade-up"
          :data-aos-delay="index * 100"
          class="group flex min-h-[250px] flex-col items-center justify-center rounded-2xl  bg-accented px-6 py-8 text-center transition-colors duration-300 hover:bg-accented/25 sm:px-7"
        >
          <div
            class="mb-4 flex size-10 items-center justify-center rounded-xl text-default transition-transform duration-300 group-hover:-translate-y-1"
          >
            <UIcon :name="method.icon" class="size-7" />
          </div>

          <h3 class="text-xl font-medium tracking-tight sm:text-2xl">
            {{ method.title }}
          </h3>

          <p class="mt-3 max-w-sm text-sm leading-6 text-muted">
            {{ method.description }}
          </p>

          <UButton
            :to="method.href"
            color="neutral"
            variant="link"
            trailing-icon="i-lucide-chevron-left"
            class="mt-4 min-h-8 justify-center p-0 text-sm font-medium  hover:text-default/60"
          >
            {{ method.action }}
          </UButton>
        </article>
      </div>
    </div>
  </section>
</template>
