import test from 'node:test'
import assert from 'node:assert/strict'
import { SITE, EXCLUDED_PATHS, publicPath, seoMetadata, descriptionText, structuredData, serializeJsonLd, detailErrorStatus, validDetailSlug } from '../shared/seo.mjs'

test('canonical only for permitted pages, strips trailing slash', () => {
  for (const path of ['/', '/about', '/contactUs', '/courses', '/blog', '/courses/python-beginner', '/blog/real-article']) {
    assert.equal(publicPath(path), true)
    assert.equal(seoMetadata({path, title: 'آموزش', description: 'متن'}).canonical, SITE + path)
  }
  assert.equal(seoMetadata({path:'/courses/python-beginner/',title:'Python',description:'متن'}).canonical,SITE+'/courses/python-beginner')
})
test('all six staging records, private and unknown paths are noindex without canonical', () => {
  for (const path of [...EXCLUDED_PATHS, ...EXCLUDED_PATHS.map(p=>p+'/'), '/account', '/auth/login', '/api/catalog/courses', '/chat', '/unknown', '/courses/filters', '/courses/a/b', '//evil.test']) {
    const m = seoMetadata({path,title:'demo',description:'demo'})
    assert.equal(m.robots,'noindex, nofollow')
    assert.equal(m.canonical,undefined)
    assert.equal(structuredData({path,kind:'course',contentTitle:'demo',contentDescription:'demo'}),undefined)
  }
})
test('description fallback, whitespace and Unicode length', () => {
  assert.equal(descriptionText('  ', null, '  آموزش   پایتون '),'آموزش پایتون')
  assert.equal(Array.from(descriptionText('😀'.repeat(200))).length,160)
})
test('safe social images and honest structured data', () => {
  const input={path:'/courses/python-beginner', title:'Python',description:'متن',kind:'course',contentTitle:'Python',contentDescription:'',image:'javascript:alert(1)'}
  assert.equal(seoMetadata(input).image,undefined)
  assert.equal(structuredData(input),undefined)
  const data=structuredData({...input,contentDescription:'مبانی پایتون',image:'/logo.png'})
  assert.equal(data['@type'],'Course')
  assert.equal(data.image,SITE+'/logo.png')
  assert.equal('offers' in data,false)
  assert.equal('instructor' in data,false)
  assert.equal(structuredData({path:'/',title:'خانه',description:'متن'})['@type'],'WebSite')
})
test('JSON-LD cannot terminate script tag', () => {
  const value={name:'</script><script>alert(1)</script>&'}
  const result=serializeJsonLd(value)
  assert.equal(result.includes('<'),false)
  assert.deepEqual(JSON.parse(result),value)
})
test('missing detail is 404; upstream failure is not a soft 404', () => {
  assert.equal(detailErrorStatus(404),404)
  assert.equal(detailErrorStatus(400),404)
  assert.equal(detailErrorStatus(429),429)
  for(const status of [500,502,503,undefined]) assert.equal(detailErrorStatus(status),503)
  for(const slug of ['filters','../x','x/y','', 'a'.repeat(141)]) assert.equal(validDetailSlug(slug),false)
  assert.equal(validDetailSlug('python-beginner'),true)
})
