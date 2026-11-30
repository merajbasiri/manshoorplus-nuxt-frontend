// Access JWT expires after 15 minutes. Renew every 14 minutes for active tabs.
// Suspended/hidden tabs are renewed on visibility restoration; /api/auth/me
// also retries refresh on 401 after browser sleep.
export default defineNuxtPlugin(() => {
  const { user, refresh } = useAuth()
  let running = false
  async function renewIfActive() {
    if (!user.value || document.visibilityState !== 'visible' || running) return
    running = true
    try { await refresh() } finally { running = false }
  }
  const onVisibility = () => { if (document.visibilityState === 'visible') void renewIfActive() }
  document.addEventListener('visibilitychange', onVisibility)
  const intervalId = window.setInterval(() => { void renewIfActive() }, 14 * 60 * 1000)
  if (import.meta.hot) import.meta.hot.dispose(() => {
    window.clearInterval(intervalId)
    document.removeEventListener('visibilitychange', onVisibility)
  })
})
