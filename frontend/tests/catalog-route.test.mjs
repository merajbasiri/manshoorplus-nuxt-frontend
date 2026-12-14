import test from 'node:test'; import assert from 'node:assert/strict';
import { catalogRoute, validQuestion } from '../server/utils/catalog-route.mjs';
import { safeImage } from '../shared/catalog-image.mjs';
test('course list category + pagination',()=>{const p=catalogRoute('courses','GET',{category:'پایتون',page:2});const u=new URL(p,'https://example.test');assert.equal(u.pathname,'/api/v2/courses');assert.equal(u.searchParams.get('category'),'پایتون');assert.equal(u.searchParams.get('page'),'2')});
test('all category does not create fictitious filter',()=>assert.equal(new URL(catalogRoute('courses','GET',{category:'all'}),'https://example.test').searchParams.has('category'),false));
test('article locale and detail',()=>assert.equal(catalogRoute('articles/python-demo','GET'),'/api/v1/articles/python-demo?locale=fa'));
test('both filter routes',()=>{assert.equal(catalogRoute('courses/filters','GET'),'/api/v2/courses/filters');assert.equal(catalogRoute('articles/filters','GET'),'/api/v1/articles/filters?locale=fa')});
test('reject unknown or traversal, methods and bounds',()=>{for(const r of ['admin','courses/../../admin','https://evil.test','courses/%2e%2e','articles/a/b'])assert.equal(catalogRoute(r,'GET'),null);assert.equal(catalogRoute('courses','POST'),null);assert.equal(catalogRoute('courses','GET',{per_page:101}),null);assert.equal(catalogRoute('courses','GET',{category:['a','b']}),null);assert.equal(catalogRoute('courses','GET',{search:'x'.repeat(101)}),null)});
test('chat POST only',()=>{assert.equal(catalogRoute('chat','POST'),'/api/v1/chatbot/ask');assert.equal(catalogRoute('chat','GET'),null);assert.equal(validQuestion('پایتون'),true);assert.equal(validQuestion('  '),false);assert.equal(validQuestion('a'.repeat(301)),false)});
test('image scheme safety',()=>{assert.equal(safeImage('javascript:alert(1)'),undefined);assert.equal(safeImage('//evil.test/a'),undefined);assert.equal(safeImage('/\n/evil.test/a'),undefined);assert.equal(safeImage('http://evil.test/a'),undefined);assert.equal(safeImage('/images/logo.png'),'/images/logo.png');assert.equal(safeImage('https://cdn.example.test/a.webp'),'https://cdn.example.test/a.webp')});

test('course advanced filters reach the upstream API', () => {
  const filters = { level: 'advanced', mode: 'in_person', city: 'کرج', sort: 'title_asc' }
  const params = new URL(catalogRoute('courses', 'GET', filters), 'https://example.test').searchParams
  for (const [key, value] of Object.entries(filters)) assert.equal(params.get(key), value)
})
test('article filters preserve false and Persian tags', () => {
  const params = new URL(catalogRoute('articles', 'GET', { tag: 'هوش مصنوعی', featured: 'false', sort: 'newest' }), 'https://example.test').searchParams
  assert.equal(params.get('locale'), 'fa')
  assert.equal(params.get('tag'), 'هوش مصنوعی')
  assert.equal(params.get('featured'), 'false')
  assert.equal(params.get('sort'), 'newest')
})
test('advanced filters reject malformed values', () => {
  for (const query of [{ level: 'unknown' }, { mode: ['online'] }, { sort: 'invalid' }, { city: 'x'.repeat(101) }]) assert.equal(catalogRoute('courses', 'GET', query), null)
  for (const query of [{ featured: 'yes' }, { featured: ['false'] }, { tag: ['a', 'b'] }]) assert.equal(catalogRoute('articles', 'GET', query), null)
})
test('filters stay scoped to the intended list route', () => {
  const params = new URL(catalogRoute('courses', 'GET', { featured: 'true', tag: 'a', level: '', sort: '' }), 'https://example.test').searchParams
  for (const key of ['featured', 'tag', 'level', 'sort']) assert.equal(params.has(key), false)
  assert.equal(catalogRoute('courses/python', 'GET', { level: 'advanced' }), '/api/v2/courses/python')
  assert.equal(catalogRoute('articles/filters', 'GET', { featured: 'true' }), '/api/v1/articles/filters?locale=fa')
})
