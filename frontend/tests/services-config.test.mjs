import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const config = JSON.parse(readFileSync(new URL('../../vercel.json', import.meta.url), 'utf8'))
test('services expose only Nitro, preserving browser API and HttpOnly cookie routes', () => {
  assert.deepEqual(config.rewrites, [{ source: '/(.*)', destination: { service: 'frontend' } }])
  assert.equal(config.services.frontend.root, 'frontend')
  assert.equal(config.services.backend.root, 'backend')
  assert.equal(config.services.backend.entrypoint, 'index:app')
  assert.deepEqual(config.services.frontend.bindings, [{
    type: 'service', service: 'backend', format: 'url', env: 'NUXT_AUTH_API_BASE',
  }])
})
test('unconfigured Nuxt runtime cannot silently call the former staging backend', () => {
  const nuxt = readFileSync(new URL('../nuxt.config.ts', import.meta.url), 'utf8')
  assert.match(nuxt, /authApiBase:\s*""/)
  assert.doesNotMatch(nuxt, /manshoorplus-auth-staging\.vercel\.app/)
})
