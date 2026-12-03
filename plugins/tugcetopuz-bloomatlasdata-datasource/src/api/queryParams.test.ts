import { endpointFor, validatedParams } from './queryParams';

describe('BloomAtlas datasource query parameters', () => {
  it('uses only registered endpoint parameters and encodes once', () => {
    const params = validatedParams({ refId: 'A', queryType: 'observations', biome: 'Temperate & conifer', month: '2', limit: 200, offset: 0 });
    expect(endpointFor('options')).toBe('/v1/preview-options');
    expect(params.toString()).toBe('biome=Temperate+%26+conifer&month=2&limit=200&offset=0');
  });
  it('drops all and rejects invalid values', () => {
    expect(validatedParams({ refId: 'A', queryType: 'observations', continent: '__all__' }).toString()).toBe('');
    expect(() => validatedParams({ refId: 'A', queryType: 'observations', month: '13' })).toThrow('month');
    expect(() => validatedParams({ refId: 'A', queryType: 'species', limit: 201 })).toThrow('limit');
  });
});

it('rejects bad pagination strings, unsafe integers and unknown types', () => {
  expect(() => validatedParams({ refId: 'A', queryType: 'species', limit: 1.5 })).toThrow('limit');
  expect(() => validatedParams({ refId: 'A', queryType: 'species', offset: Number.MAX_SAFE_INTEGER + 1 })).toThrow('offset');
  expect(() => endpointFor('bogus' as never)).toThrow('Unknown');
});
