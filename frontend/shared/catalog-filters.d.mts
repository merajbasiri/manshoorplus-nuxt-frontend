export type CatalogKind = 'course' | 'article'
export type FilterOption = { label: string; value: string }
export type FilterFacet = { name?: string; label?: string; value?: string }
export type CatalogFilterState = {
  category: string; search: string; level: string; mode: string; city: string;
  sort: string; tag: string; featured: string
}
export function createCatalogFilters(): CatalogFilterState
export const sortOptions: FilterOption[]
export const featuredOptions: FilterOption[]
export function filterOptions(items: readonly FilterFacet[] | null | undefined, allLabel: string): FilterOption[]
export function buildCatalogQuery(kind: CatalogKind, filters: CatalogFilterState, page?: number, perPage?: number): Record<string, string | number>
export function applyCatalogFilters(filters: CatalogFilterState): { filters: CatalogFilterState; page: number }
