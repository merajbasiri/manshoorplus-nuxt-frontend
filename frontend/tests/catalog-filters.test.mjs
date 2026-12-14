import test from 'node:test'
import assert from 'node:assert/strict'
import { createCatalogFilters, filterOptions, buildCatalogQuery, applyCatalogFilters } from '../shared/catalog-filters.mjs'
import { catalogRoute } from '../server/utils/catalog-route.mjs'

test('default filters preserve list defaults and omit optional sentinels', () => {
  for (const kind of ['course', 'article']) {
    assert.deepEqual(buildCatalogQuery(kind, createCatalogFilters()), {category:'all', search:'', page:1, per_page:12})
  }
  assert.equal(buildCatalogQuery('course', createCatalogFilters(), 1, 4).per_page, 4)
})
test('course query forwards supported fields and excludes article fields', () => {
  const state = {...createCatalogFilters(), category:'پایتون', search:'  آموزش  ', level:'advanced', mode:'in_person', city:'کرج', sort:'newest', tag:'ignored', featured:'false'}
  const query = buildCatalogQuery('course', state, 2)
  assert.deepEqual(query, {category:'پایتون',search:'آموزش',page:2,per_page:12,level:'advanced',mode:'in_person',city:'کرج',sort:'newest'})
  const url = new URL(catalogRoute('courses','GET',query),'https://example.test')
  assert.equal(url.searchParams.get('level'),'advanced')
  assert.equal(url.searchParams.get('city'),'کرج')
})
test('article query preserves false and Persian tag without leaking course fields', () => {
  const query = buildCatalogQuery('article', {...createCatalogFilters(), tag:'هوش مصنوعی', featured:'false', sort:'title_desc', level:'advanced'})
  assert.equal(query.featured,'false')
  assert.equal(query.tag,'هوش مصنوعی')
  assert.equal('level' in query,false)
  const url = new URL(catalogRoute('articles','GET',query),'https://example.test')
  assert.equal(url.searchParams.get('featured'),'false')
  assert.equal(url.searchParams.get('locale'),'fa')
})
test('facet options use backend values, handle missing data and deduplicate', () => {
  assert.deepEqual(filterOptions(undefined,'همه'),[{label:'همه',value:'all'}])
  assert.deepEqual(filterOptions([{name:'پایتون',slug:'python'},{value:'advanced',label:'پیشرفته'},{name:'پایتون'},{value:'all',label:'duplicate'},{name:''},null],'همه'),
    [{label:'همه',value:'all'},{label:'پایتون',value:'پایتون'},{label:'پیشرفته',value:'advanced'}])
})
test('apply copies the draft and resets page, reset restores defaults', () => {
  const draft = createCatalogFilters()
  draft.level = 'advanced'
  const applied = applyCatalogFilters(draft)
  assert.equal(applied.page,1)
  draft.level = 'beginner'
  assert.equal(applied.filters.level,'advanced')
  assert.equal(applyCatalogFilters(createCatalogFilters()).filters.level,'all')
})
