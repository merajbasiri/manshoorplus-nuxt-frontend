<script setup lang="ts">
const router = useRouter()

const goBack = (): void => {
  router.back()
}
</script>

<template>
  <div class="flex min-h-svh flex-col">
    <div class="absolute top-4 flex gap-2.5 left-4 m-4 z-50">
      <UColorModeButton size="xl" color="primary" />
      <UButton
        variant="solid"
        color="error"
        label="بازگشت"
        icon="i-lucide-undo-2"
        @click="goBack"
      />
    </div>
    <slot />
  </div>
</template>