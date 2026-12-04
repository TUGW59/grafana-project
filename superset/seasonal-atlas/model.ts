export const months = [
  'Jan',
  'Feb',
  'Mar',
  'Apr',
  'May',
  'Jun',
  'Jul',
  'Aug',
  'Sep',
  'Oct',
  'Nov',
  'Dec',
  'Unknown',
];
export const continents = [
  'Africa',
  'Asia',
  'Europe',
  'North America',
  'Oceania',
  'South America',
  'Unknown',
];
export interface Row {
  continent: string;
  observation_month: number;
  observations: number;
  snapshot_version: string;
}

export function observationMatrix(rows: Row[]) {
  const labels = [
    ...continents.slice(0, -1),
    ...new Set(
      rows
        .map(row => row.continent)
        .filter(label => Boolean(label) && !continents.includes(label)),
    ),
    'Unknown',
  ];
  const values = labels.map(() => months.map(() => 0));
  const versions = new Set<string>();
  let total = 0;
  for (const row of rows) {
    const count = Number(row.observations);
    if (!Number.isSafeInteger(count) || count < 0) continue;
    let index = labels.indexOf(row.continent);
    if (index === -1) index = labels.length - 1;
    const month = Number(row.observation_month);
    values[index][
      Number.isInteger(month) && month >= 1 && month <= 12 ? month - 1 : 12
    ] += count;
    total += count;
    if (row.snapshot_version) versions.add(row.snapshot_version);
  }
  return { labels, values, total, versions: [...versions] };
}
