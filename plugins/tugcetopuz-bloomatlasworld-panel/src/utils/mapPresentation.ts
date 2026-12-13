// Sabit renkler: filtre değiştiğinde bir türün rengi değişmez. Renk tek bilgi kanalı değildir.
const speciesColors = new Map<string, string>([
  ['rosa-canina', '#ad365f'],
  ['tulipa-gesneriana', '#b74a29'],
  ['lavandula-angustifolia', '#7552a5'],
  ['lotus-nucifera', '#a24790'],
  ['lupinus-polyphyllus', '#3d62a7'],
  ['passiflora-caerulea', '#167f91'],
  ['protea-cynaroides', '#80543b'],
  ['prunus-serrulata', '#c34d75'],
  ['strelitzia-reginae', '#a06b14'],
  ['anigozanthos-manglesii', '#6c792b'],
  ['echinacea-purpurea', '#594184'],
]);
export function mapSpeciesColor(id: string): string {
  return speciesColors.get(id) ?? '#536b72';
}
export function mapSpeciesCounts<T extends { speciesId: string }>(rows: readonly T[]) {
  const counts = new Map<string, number>();
  for (const row of rows) {
    counts.set(row.speciesId, (counts.get(row.speciesId) ?? 0) + 1);
  }
  return Array.from(counts, ([id, count]) => ({ id, count })).sort((a, b) => a.id.localeCompare(b.id));
}
