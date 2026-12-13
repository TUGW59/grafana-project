// Yalnızca sorgudan dönen gözlemleri sayar; popülasyon veya fenoloji tahmini yapmaz.
export interface ObservationForAnalysis {
  id: string;
  speciesId: string;
  latitude: number;
  longitude: number;
  country: string;
  continent: string;
  biome: string;
  observedAt: string;
}
export interface Viewport {
  x: number;
  y: number;
  zoom: number;
}
export const INITIAL_VIEW: Viewport = { x: 480, y: 240, zoom: 1 };

export function viewport(x: number, y: number, zoom: number): Viewport {
  const z = Math.max(1, Math.min(8, zoom));
  const halfWidth = 480 / z;
  const halfHeight = 240 / z;
  return {
    x: Math.max(halfWidth, Math.min(960 - halfWidth, x)),
    y: Math.max(halfHeight, Math.min(480 - halfHeight, y)),
    zoom: z,
  };
}

export function point(o: ObservationForAnalysis) {
  return { x: (o.longitude + 180) * (960 / 360), y: (90 - o.latitude) * (480 / 180) };
}

// Izgara başlangıcından sonra komşu hücrelerde çakışabilecek markerları birleştir.
// Koordinatları değiştirmez; aynı konumdaki kayıtlar listeden tek tek seçilebilir.
export function groupObservations<T extends ObservationForAnalysis>(rows: readonly T[], zoom: number) {
  const scale = Math.max(1, Math.min(8, zoom));
  const size = 32 / scale;
  const bins = new Map<string, T[]>();
  for (const row of [...rows].sort((a, b) => a.id.localeCompare(b.id))) {
    const p = point(row);
    const key = `${Math.floor(p.x / size)}:${Math.floor(p.y / size)}`;
    const group = bins.get(key) ?? [];
    group.push(row);
    bins.set(key, group);
  }
  const makeGroup = (items: T[]) => {
    const sorted = [...items].sort((a, b) => a.id.localeCompare(b.id));
    const points = sorted.map(point);
    return {
      id: JSON.stringify(sorted.map((o) => o.id)),
      items: sorted,
      x: points.reduce((sum, p) => sum + p.x, 0) / points.length,
      y: points.reduce((sum, p) => sum + p.y, 0) / points.length,
    };
  };
  const groups = Array.from(bins.values()).map(makeGroup);
  // Birleşmeden sonra merkez değişebildiği için en yakın çifti tekrar hesapla.
  // 18 birimlik seçili dış halka dahil, 38 birim merkez aralığı bırak.
  const minDistanceSquared = (38 / scale) ** 2;
  while (groups.length > 1) {
    let best = minDistanceSquared;
    let first = -1;
    let second = -1;
    for (let i = 0; i < groups.length; i++) {
      for (let j = i + 1; j < groups.length; j++) {
        const distance = (groups[i].x - groups[j].x) ** 2 + (groups[i].y - groups[j].y) ** 2;
        if (distance < best) {
          best = distance;
          first = i;
          second = j;
        }
      }
    }
    if (first < 0) {
      break;
    }
    groups[first] = makeGroup([...groups[first].items, ...groups[second].items]);
    groups.splice(second, 1);
  }
  return groups;
}

export function summarizeObservations(rows: readonly ObservationForAnalysis[]) {
  const continents = new Map<string, number>();
  const months = Array<number>(12).fill(0);
  let unknownMonth = 0;
  for (const row of rows) {
    const key = row.continent || 'Unresolved';
    continents.set(key, (continents.get(key) ?? 0) + 1);
    // ISO tarihinden yalnız gözlem ayını al; geçersiz tarihleri ayrı say.
    const date = row.observedAt;
    const parsed = /^\d{4}-\d{2}-\d{2}$/.test(date) ? new Date(`${date}T00:00:00Z`) : null;
    if (parsed && Number.isFinite(parsed.getTime()) && parsed.toISOString().slice(0, 10) === date) {
      months[parsed.getUTCMonth()] += 1;
    } else {
      unknownMonth += 1;
    }
  }
  return {
    total: rows.length,
    species: new Set(rows.map((row) => row.speciesId)).size,
    countryKnown: rows.filter((row) => !!row.country && !!row.continent).length,
    biomeKnown: rows.filter((row) => !!row.biome).length,
    months,
    unknownMonth,
    continents: Array.from(continents.entries()).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])),
  };
}
