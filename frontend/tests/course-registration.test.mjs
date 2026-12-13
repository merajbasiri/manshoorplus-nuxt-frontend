import test from 'node:test'
import assert from 'node:assert/strict'
import {normalizeRegistration, normalizePhone, registrationEnabled, sameRegistrationOrigin, validRegistrationKey, registrationReceipt} from '../shared/course-registration.mjs'
const id = '12345678-1234-4234-8234-123456789abc'
const payload = {full_name:'  هنرجوی   تست ',phone:'۰۹۱۲-۳۴۵۶۷۸۹',course_id:id,preferred_mode:'online',consent:true}
test('normalizes Persian and Arabic phone digits and optional fields', () => {
  assert.equal(normalizePhone('٠٩١٢٣٤٥٦٧٨٩'),'09123456789')
  assert.deepEqual(normalizeRegistration(payload),{full_name:'هنرجوی تست',phone:'09123456789',course_id:id,session_id:null,preferred_mode:'online',city:null,message:null,consent:true})
})
test('rejects invalid input, unconsented requests and extra fields', () => {
  for(const patch of [{phone:'123'},{consent:false},{course_id:'bad'},{session_id:'bad'},{preferred_mode:'other'},{full_name:' '},{message:'x'.repeat(1501)},{city:123},{status:'paid'}]) assert.equal(normalizeRegistration({...payload,...patch}),null)
})
test('origin and protocol must match and cross-site is denied', () => {
  assert.equal(sameRegistrationOrigin('https://example.test','example.test','https:','same-origin'),true)
  for(const origin of [undefined,'https://evil.test','http://example.test','https://example.test/path','null']) assert.equal(sameRegistrationOrigin(origin,'example.test','https:'),false)
  assert.equal(sameRegistrationOrigin('https://example.test','example.test','https:','cross-site'),false)
})
test('feature flag defaults off and receipt does not disclose extra fields', () => {
  for(const v of [undefined,false,'false','1',1]) assert.equal(registrationEnabled(v),false)
  assert.equal(registrationEnabled('true'),true)
  assert.equal(validRegistrationKey(id),true)
  assert.equal(validRegistrationKey('bad'),false)
  assert.deepEqual(registrationReceipt({id,status:'new',phone:'private'}),{id,status:'new'})
  assert.equal(registrationReceipt({id,status:'unknown'}),null)
})
