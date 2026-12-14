export default defineEventHandler(async event => {
  await authRevokeSession(event)
  setResponseStatus(event, 204)
  return null
})
