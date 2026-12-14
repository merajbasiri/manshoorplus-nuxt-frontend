import test from 'node:test'
import assert from 'node:assert/strict'
import {authMutationOrigin,safeAuthRedirect,shouldClearRefresh,sessionIdValid} from '../shared/auth-safety.mjs'
test('mutations require a matching complete origin',()=>{
  assert.equal(authMutationOrigin('https://example.test','example.test','https:'),true)
  for(const origin of [undefined,'http://example.test','https://other.test','null']) assert.equal(authMutationOrigin(origin,'example.test','https:'),false)
  assert.equal(authMutationOrigin('https://example.test','example.test','https:','cross-site'),false)
})
test('redirects stay within local non-auth paths',()=>{
  assert.equal(safeAuthRedirect('/courses/python?x=1#detail'),'/courses/python?x=1#detail')
  for(const value of [undefined,[], 'https://evil.test','//evil.test','/\\evil.test','/%2f%2fevil.test','/auth/login','/a/../auth/register','/%61uth/login','/\n/evil.test']) assert.equal(safeAuthRedirect(value),'/account')
})
test('temporary errors and refresh conflicts preserve cookies',()=>{
  for(const status of [undefined,409,429,500,502,503,504]) assert.equal(shouldClearRefresh(status),false)
  assert.equal(shouldClearRefresh(401),true)
})
test('only UUID session ids are accepted',()=>{
  assert.equal(sessionIdValid('12345678-1234-4234-8234-123456789abc'),true)
  for(const id of ['../logout','abc',null,'12345678-1234-4234-8234-123456789abc/extra']) assert.equal(sessionIdValid(id),false)
})
