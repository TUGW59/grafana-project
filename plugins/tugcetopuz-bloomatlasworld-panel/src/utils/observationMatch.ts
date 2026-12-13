import type { PreviewObservation } from '../adapters/previewRows';

type Features = Pick<PreviewObservation, 'biome' | 'continent' | 'observationMonth'>;
type MatchFeature = 'biome' | 'continent' | 'month';
export const matchWeights: Record<MatchFeature, number> = { biome: 5, continent: 2, month: 3 };

function monthSimilarity(a?: number, b?: number) {
  if (
    a === undefined ||
    b === undefined ||
    !Number.isInteger(a) ||
    !Number.isInteger(b) ||
    a < 1 ||
    a > 12 ||
    b < 1 ||
    b > 12
  ) {
    return undefined;
  }
  const distance = Math.abs(a - b);
  return 1 - Math.min(distance, 12 - distance) / 6;
}

export function compareFeatures(selected: Features, other: Features, weights = matchWeights) {
  const evidence: Array<{ feature: MatchFeature; similarity: number }> = [];
  if (selected.biome && other.biome) {
    evidence.push({ feature: 'biome', similarity: Number(selected.biome === other.biome) });
  }
  if (selected.continent && other.continent) {
    evidence.push({ feature: 'continent', similarity: Number(selected.continent === other.continent) });
  }
  const month = monthSimilarity(selected.observationMonth, other.observationMonth);
  if (month !== undefined) {
    evidence.push({ feature: 'month', similarity: month });
  }
  const total = Object.values(weights).reduce((sum, weight) => sum + weight, 0);
  const available = evidence.filter((item) => weights[item.feature] > 0);
  const comparable = available.reduce((sum, item) => sum + weights[item.feature], 0);
  const score = available.reduce((sum, item) => sum + weights[item.feature] * item.similarity, 0) / total;
  return { score, coverage: comparable / total, evidence: available };
}

export function rankObservationMatches(
  selected: PreviewObservation,
  rows: PreviewObservation[],
  weights = matchWeights
) {
  const seen = new Set<string>();
  return rows
    .flatMap((row) => {
      if (row.id === selected.id || row.speciesId === selected.speciesId || seen.has(row.id)) {
        return [];
      }
      seen.add(row.id);
      const match = compareFeatures(selected, row, weights);
      return match.score > 0 && match.evidence.length >= 2 ? [{ row, ...match }] : [];
    })
    .sort((a, b) => b.score - a.score || b.coverage - a.coverage || a.row.id.localeCompare(b.row.id));
}
