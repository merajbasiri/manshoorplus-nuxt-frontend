<template>
  <div class="min-h-screan flex flex-col">
    <LayoutHeader />
    <main class="flex-1 w-full ">
      <slot />
    </main>
    <LayoutFooter />
  </div>
</template>
