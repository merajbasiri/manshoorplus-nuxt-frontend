import test from 'node:test'
import assert from 'node:assert/strict'
import {normalizeContact, contactReceipt} from '../shared/contact-form.mjs'
const good={full_name:'  نام آزمایشی ',email:'',phone:'۰۹۱۲-۳۴۵۶۷۸۹',subject:'support',message:'متن پیام آزمایشی',consent:true}
test('normalizes contact input and optional email',()=>{
  assert.deepEqual(normalizeContact(good),{...good,full_name:'نام آزمایشی',email:null,phone:'09123456789'})
})
test('rejects invalid fields and missing consent',()=>{
  for(const patch of [{phone:'bad'},{consent:false},{email:'bad'},{subject:'admin'},{message:'short'},{message:'x'.repeat(2001)},{status:'paid'},{full_name:'a'},{email:123}]) assert.equal(normalizeContact({...good,...patch}),null)
})
test('receipt exposes only identifier',()=>{
  const id='12345678-1234-4234-8234-123456789abc'
  assert.deepEqual(contactReceipt({id,phone:'private'}),{id})
  assert.equal(contactReceipt({id:'invalid'}),null)
})
