import type { BloomAtlasQuery, QueryType } from '../types';

const allowed: Record<QueryType, readonly string[]> = {
  observations: ['continent', 'country', 'biome', 'month', 'speciesId', 'observationId', 'focusId', 'limit', 'offset'],
  species: ['limit', 'offset'],
  options: [],
  stories: [],
  gallery: [],
  'country-coverage': [],
};

export const endpointFor = (type: QueryType): string => {
  if (!Object.prototype.hasOwnProperty.call(allowed, type)) {
    throw new Error('Unknown dataset');
  }
  return `/v1/${type === 'options' ? 'preview-options' : type}`;
};

export function validatedParams(
  query: BloomAtlasQuery,
  resolve: (value: string) => string = (value) => value
): URLSearchParams {
  endpointFor(query.queryType);
  const params = new URLSearchParams();
  for (const key of allowed[query.queryType]) {
    const raw = query[key as keyof BloomAtlasQuery];
    if (raw === undefined || raw === null || raw === '' || raw === '__all__') {
      continue;
    }
    if (typeof raw !== 'string' && typeof raw !== 'number') {
      throw new Error(`Invalid ${key}`);
    }
    const value = typeof raw === 'string' ? resolve(raw).trim() : String(raw);
    if (!value || value === '__all__') {
      continue;
    }
    if (/\$\{?\w+/.test(value)) {
      throw new Error(`Unresolved template value for ${key}`);
    }
    if (key === 'month' && !/^(?:[1-9]|1[0-2])$/.test(value)) {
      throw new Error('month must be 1–12');
    }
    if (key === 'limit' || key === 'offset') {
      const n = Number(value);
      if (!/^\d+$/.test(value) || !Number.isSafeInteger(n) || n < 0 || (key === 'limit' && (n < 1 || n > 200))) {
        throw new Error(`Invalid ${key}`);
      }
    }
    if (
      ['continent', 'country', 'biome', 'speciesId', 'observationId', 'focusId'].includes(key) &&
      typeof raw !== 'string'
    ) {
      throw new Error(`Invalid ${key}`);
    }
    params.set(key, value);
  }
  return params;
}
