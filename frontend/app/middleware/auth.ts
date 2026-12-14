// Guard protected routes after hydration. Client /api/auth/me can set rotated
// HttpOnly cookies; Nuxt SSR subrequests may not forward Set-Cookie reliably.
export default defineNuxtRouteMiddleware(async (to) => {
  if (import.meta.server) return
  const { fetchUser } = useAuth()
  let user
  try { user = await fetchUser(true) }
  catch { throw createError({ statusCode: 503, statusMessage: 'Authentication temporarily unavailable', fatal: true }) }
  if (!user) return navigateTo({ path: '/auth/login', query: { redirect: to.fullPath } })
})
