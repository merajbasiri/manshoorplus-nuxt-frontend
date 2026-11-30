<script setup lang="ts">
type SocialPlatform = "instagram" | "linkedin" | "github";

interface SocialLink {
  platform: SocialPlatform;
  href: string;
}

interface TeamMember {
  id: string;
  name: string;
  role: string;
  avatar?: string;
  social?: SocialLink[];
}

interface Props {
  title?: string;
  description?: string;
  members?: TeamMember[];
}

/** برچسب دسترس‌پذیر هر پلتفرم — برای `aria-label` لینک. */
const SOCIAL_LABELS: Record<SocialPlatform, string> = {
  instagram: "اینستاگرام",
  linkedin: "لینکدین",
  github: "گیت‌هاب",
};

withDefaults(defineProps<Props>(), {
  description:
    "گروهی از مهندسان، مدرسان و متخصصان محصول که مسیر یادگیری را از تمرین‌های پایه تا پروژه‌های واقعی صنعتی طراحی می‌کنند و در تمام مسیر همراه دانشجوها می‌مانند.",

  members: (): TeamMember[] => {
    const social = (): SocialLink[] => [
      { platform: "instagram", href: "https://www.instagram.com/" },
      { platform: "linkedin", href: "https://www.linkedin.com/" },
      { platform: "github", href: "https://github.com/" },
    ];

    return [
      {
        id: "team-1",
        name: "دکتر خیری",
        role: "بنیان‌گذار و مدیرعامل",
        avatar: "/images/about/team-member-01.png",
        social: social(),
      },
      {
        id: "team-2",
        name: "معراج بصیری",
        role: "مدیر فنی",
        avatar: "/images/about/team-member-02.png",
        social: social(),
      },
      {
        id: "team-3",
        name: "رامتین محمودی",
        role: "متخصص وب",
        avatar: "/images/about/team-member-03.png",
        social: social(),
      },
      {
        id: "team-4",
        name: "یکتا عرفانی",
        role: "تولید محتوا و مدیا",
        avatar: "/images/about/team-member-04.png",
        social: social(),
      },
    ];
  },
});

defineOptions({ name: "TeamSection" });

const uid = useId();
const headingId = `${uid}-team`;
</script>

<template>
  <section
    dir="rtl"
    :aria-labelledby="title ? headingId : undefined"
    class="bg-default py-12 sm:py-14 lg:py-16"
  >
    <UContainer>
      <div class="flex flex-col gap-12">
        <!-- سربرگ: تیتر + توضیح -->
        <div
          data-aos="fade-up"
          class="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between lg:gap-12"
        >
          <h2
            :id="headingId"
            class="mt-0 mb-0 max-w-lg font-extrabold tracking-tight leading-tight text-highlighted sm:text-3xl"
          >
            معرفی تیم 
            <span class="text-secondary"> منشور </span>
            <span class="text-primary"> پلاس </span>
          </h2>

          <p
            v-if="description"
            class="max-w-sm text-paragraph-base text-muted opacity-80"
          >
            {{ description }}
          </p>
        </div>

        <!-- شبکهٔ کارت‌ها: ۱ / ۲ / ۳ ستون -->
        <ul
          v-if="members.length > 0"
          role="list"
          class="grid grid-cols-1 gap-2 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4"
        >
          <li
            v-for="(member, index) in members"
            :key="member.id"
            data-aos="fade-up"
            :data-aos-delay="index * 100"
            class="relative flex aspect-square flex-col items-center justify-center gap-5 rounded-card bg-muted p-4 text-center ring-1 ring-default/40 transition-colors duration-base ease-(--app-ease-out-soft) hover:bg-elevated sm:p-4"
          >
            <!-- آیکون «+» تزئینی گوشهٔ بالا -->
            <!-- <UIcon
              name="i-lucide-plus"
              class="absolute start-6 top-6 size-6 text-highlighted sm:start-10 sm:top-10"
              aria-hidden="true"
            /> -->

            <!-- آواتار یا جانشین -->
            <img
              v-if="member.avatar"
              :src="member.avatar"
              :alt="member.name"
              width="500"
              height="500"
              loading="lazy"
              decoding="async"
              class="size-30 shrink-0 rounded-full bg-elevated object-cover"
            />
            <span
              v-else
              class="grid size-30 shrink-0 place-items-center rounded-full bg-elevated text-muted"
              aria-hidden="true"
            >
              <UIcon name="i-lucide-user-round" class="size-15" />
            </span>

            <!-- نام و نقش -->
            <div class="flex flex-col items-center">
              <h3
                class="mt-0 mb-2 text-lg font-semibold leading-tight text-highlighted"
              >
                {{ member.name }}
              </h3>
              <p
                v-if="member.role"
                class="mt-0.5 text-paragraph-base leading-tight text-muted"
              >
                {{ member.role }}
              </p>
            </div>

            <!-- شبکه‌های اجتماعی: ستون گوشهٔ پایین -->
            <ul
              v-if="member.social?.length"
              role="list"
              class="absolute end-5 bottom-6 flex flex-col gap-3 sm:end-8 sm:bottom-10"
              :aria-label="`شبکه‌های اجتماعی ${member.name}`"
            >
              <li v-for="link in member.social" :key="link.platform">
                <a
                  :href="link.href"
                  target="_blank"
                  rel="noopener noreferrer"
                  class="block rounded-sm p-0.5 text-highlighted transition-colors duration-fast ease-out-soft hover:text-primary focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
                  :aria-label="`${member.name} در ${SOCIAL_LABELS[link.platform]}`"
                >
                  <UIcon
                    :name="`i-simple-icons-${link.platform}`"
                    class="size-5"
                    aria-hidden="true"
                  />
                </a>
              </li>
            </ul>
          </li>
        </ul>
      </div>
    </UContainer>
  </section>
</template>
