import { mapSpeciesColor, mapSpeciesCounts } from './mapPresentation';

describe('Map species presentation', () => {
  it('assigns a stable distinct color to each of the eleven known species', () => {
    const ids = [
      'rosa-canina',
      'tulipa-gesneriana',
      'lavandula-angustifolia',
      'lotus-nucifera',
      'lupinus-polyphyllus',
      'passiflora-caerulea',
      'protea-cynaroides',
      'prunus-serrulata',
      'strelitzia-reginae',
      'anigozanthos-manglesii',
      'echinacea-purpurea',
    ];
    expect(new Set(ids.map(mapSpeciesColor)).size).toBe(11);
    expect(mapSpeciesColor('unknown')).toBe('#536b72');
    expect(mapSpeciesColor(ids[0])).toBe(mapSpeciesColor('rosa-canina'));
  });
  it('counts filtered records by species without changing the source rows', () => {
    const rows = [{ speciesId: 'rose' }, { speciesId: 'lotus' }, { speciesId: 'rose' }];
    expect(mapSpeciesCounts(rows)).toEqual([
      { id: 'lotus', count: 1 },
      { id: 'rose', count: 2 },
    ]);
    expect(mapSpeciesCounts(rows.slice(1, 2))).toEqual([{ id: 'lotus', count: 1 }]);
    expect(mapSpeciesCounts([])).toEqual([]);
  });
});
