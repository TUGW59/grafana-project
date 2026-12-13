import type { PreviewObservation } from '../adapters/previewRows';
import { compareFeatures, rankObservationMatches } from './observationMatch';

function row(id: string, extra: Partial<PreviewObservation> = {}): PreviewObservation {
  return {
    id,
    speciesId: id,
    continent: 'Africa',
    biome: 'Forest',
    observationMonth: 12,
    latitude: 0,
    longitude: 0,
    country: '',
    observedAt: '',
    photoUrl: '',
    photoLicense: '',
    photoAttribution: '',
    observer: '',
    observationLicense: '',
    sourceUrl: '',
    photoSourceUrl: '',
    ecoregion: '',
    ...extra,
  };
}

it('uses cyclic months and scores missing features against the full weight', () => {
  const pair = compareFeatures(row('a'), row('b', { observationMonth: 1, continent: '' }));
  expect(pair.score).toBeCloseTo(0.75);
  expect(pair.coverage).toBeCloseTo(0.8);
  expect(pair.evidence.map((feature) => feature.feature)).toEqual(['biome', 'month']);
});

it('excludes the source and its species, deduplicates and orders ties by ID', () => {
  const source = row('a');
  const candidates = [
    source,
    row('same', { speciesId: 'a' }),
    row('c'),
    row('b'),
    row('b'),
    row('sparse', { biome: '', continent: '' }),
    row('different', { biome: 'Desert', continent: 'Europe', observationMonth: 6 }),
  ];
  expect(rankObservationMatches(source, candidates).map((match) => match.row.id)).toEqual(['b', 'c']);
  expect(rankObservationMatches(source, [])).toEqual([]);
});
