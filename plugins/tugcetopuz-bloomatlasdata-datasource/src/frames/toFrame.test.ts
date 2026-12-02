import { FieldType } from '@grafana/data';
import { rowsToFrame } from './toFrame';

describe('BloomAtlas frame parity', () => {
  it('preserves refId, typed empty columns and null values', () => {
    const empty = rowsToFrame('observations', 'A', { items: [] });
    expect(empty.refId).toBe('A');
    expect(empty.fields.find((field) => field.name === 'latitude')?.type).toBe(FieldType.number);
    const one = rowsToFrame('species', 'B', { items: [{ id: 'x', scientificName: 'X', commonName: null, family: null, taxonomyUrl: null }] });
    expect(one.fields.find((field) => field.name === 'commonName')?.values[0]).toBeNull();
  });
  it('rejects malformed payloads instead of inventing rows', () => {
    expect(() => rowsToFrame('gallery', 'E', { rows: [] })).toThrow('items');
  });
});

it('rejects malformed rows and invalid numeric fields', () => {
  expect(() => rowsToFrame('observations', 'A', { items: [null] })).toThrow('Malformed');
  expect(() => rowsToFrame('observations', 'A', { items: [{ latitude: '1' }] })).toThrow('latitude');
});
