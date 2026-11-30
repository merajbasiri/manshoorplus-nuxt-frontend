import { setResponseStatus } from 'h3'
export default defineEventHandler(async (event) => {
  await authLogout(event)
  setResponseStatus(event, 204)
  return null
})
