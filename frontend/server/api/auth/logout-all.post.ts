export default defineEventHandler(async event => {
  await authLogoutAll(event)
  setResponseStatus(event, 204)
  return null
})
