import { FieldType, toDataFrame, type DataFrame } from '@grafana/data';
import type { QueryType } from '../types';

type Column = { name: string; type: FieldType };
const columns: Record<QueryType, Column[]> = {
  observations: [
    ['id', FieldType.string],
    ['speciesId', FieldType.string],
    ['country', FieldType.string],
    ['countryCode', FieldType.string],
    ['continent', FieldType.string],
    ['biome', FieldType.string],
    ['observationMonth', FieldType.number],
    ['latitude', FieldType.number],
    ['longitude', FieldType.number],
    ['observedAt', FieldType.string],
    ['photoUrl', FieldType.string],
    ['photoLicense', FieldType.string],
    ['photoAttribution', FieldType.string],
    ['observer', FieldType.string],
    ['observationLicense', FieldType.string],
    ['sourceUrl', FieldType.string],
    ['photoSourceUrl', FieldType.string],
    ['ecoregion', FieldType.string],
    ['matchingTotal', FieldType.number],
  ].map(([name, type]) => ({ name: name as string, type: type as FieldType })),
  species: [
    ['id', FieldType.string],
    ['scientificName', FieldType.string],
    ['commonName', FieldType.string],
    ['family', FieldType.string],
    ['taxonomyUrl', FieldType.string],
  ].map(([name, type]) => ({ name: name as string, type: type as FieldType })),
  options: [
    ['kind', FieldType.string],
    ['value', FieldType.string],
    ['label', FieldType.string],
  ].map(([name, type]) => ({ name: name as string, type: type as FieldType })),
  stories: [
    ['speciesId', FieldType.string],
    ['scientificName', FieldType.string],
    ['text', FieldType.string],
    ['scope', FieldType.string],
    ['publisher', FieldType.string],
    ['sourceUrl', FieldType.string],
    ['accessedAt', FieldType.string],
    ['status', FieldType.string],
    ['dataVersion', FieldType.string],
  ].map(([name, type]) => ({ name: name as string, type: type as FieldType })),
  gallery: [
    ['speciesId', FieldType.string],
    ['scientificName', FieldType.string],
    ['rank', FieldType.number],
    ['fileTitle', FieldType.string],
    ['filePage', FieldType.string],
    ['previewUrl', FieldType.string],
    ['width', FieldType.number],
    ['height', FieldType.number],
    ['artist', FieldType.string],
    ['credit', FieldType.string],
    ['licenseName', FieldType.string],
    ['licenseUrl', FieldType.string],
    ['status', FieldType.string],
  ].map(([name, type]) => ({ name: name as string, type: type as FieldType })),
  'country-coverage': [
    ['iso2', FieldType.string],
    ['iso3', FieldType.string],
    ['m49', FieldType.string],
    ['displayNameEn', FieldType.string],
    ['displayNameTr', FieldType.string],
    ['scope', FieldType.string],
    ['observationCount', FieldType.number],
    ['speciesCount', FieldType.number],
  ].map(([name, type]) => ({ name: name as string, type: type as FieldType })),
};

export function rowsToFrame(type: QueryType, refId: string, payload: unknown): DataFrame {
  const items = Array.isArray(payload) ? payload : (payload as { items?: unknown[] })?.items;
  if (!Array.isArray(items)) {
    throw new Error('BloomAtlas API response must contain items[]');
  }
  const schema = columns[type];
  if (!schema) {
    throw new Error('Unknown dataset');
  }
  for (const row of items) {
    if (!row || typeof row !== 'object' || Array.isArray(row)) {
      throw new Error('Malformed row');
    }
  }
  return toDataFrame({
    refId,
    fields: schema.map((column) => ({
      ...column,
      values: items.map((row) => {
        const value = (row as Record<string, unknown>)[column.name] ?? null;
        if (
          value !== null &&
          (column.type === FieldType.number
            ? typeof value !== 'number' || !Number.isFinite(value)
            : typeof value !== 'string')
        ) {
          throw new Error(`Invalid field: ${column.name}`);
        }
        return value;
      }),
    })),
  });
}
