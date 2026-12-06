#!/usr/bin/env node
// Aggregate-only evaluation. Use a local candidate snapshot as the input.
const fs = require('node:fs');
const path = require('node:path');
const plugin = path.resolve(__dirname, '../../plugins/tugcetopuz-bloomatlasworld-panel');
const ts = require(path.join(plugin, 'node_modules/typescript'));
require.extensions['.ts'] = (module, filename) => module._compile(
  ts.transpileModule(fs.readFileSync(filename, 'utf8'), {
    compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS },
  }).outputText, filename,
);
const { rankObservationMatches, matchWeights } = require(path.join(plugin, 'src/utils/observationMatch.ts'));
const snapshot = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const rows = snapshot.observations.filter(row => !row.demo && row.ecoregion);
const cases = rows.flatMap(query => {
  const candidates = rows.filter(row => row.speciesId !== query.speciesId);
  const relevant = candidates.filter(row => row.ecoregion === query.ecoregion).length;
  return relevant ? [{ query, candidates, relevant }] : [];
});
const metrics = new Map(['full','without biome','without continent','without month','biome only','random'].map(key =>
  [key, { hit: 0, precision: 0, recommends: 0 }],
));
function accumulate(key, hits, eligible) {
  const current = metrics.get(key);
  current.hit += Number(hits > 0);
  current.precision += hits / 3;
  current.recommends += Number(eligible);
}
for (const { query, candidates, relevant } of cases) {
  const count = choices => choices.slice(0, 3).filter(row => row.ecoregion === query.ecoregion).length;
  for (const feature of [undefined, 'biome', 'continent', 'month']) {
    const weights = feature ? { ...matchWeights, [feature]: 0 } : matchWeights;
    const ranked = rankObservationMatches(query, candidates, weights);
    accumulate(feature ? `without ${feature}` : 'full', count(ranked.map(item => item.row)), ranked.length > 0);
  }
  const biome = candidates.filter(row => query.biome && row.biome === query.biome)
    .sort((a, b) => a.id.localeCompare(b.id));
  accumulate('biome only', count(biome), biome.length > 0);
  const random = metrics.get('random');
  const k = Math.min(candidates.length, 3);
  let noHit = 1;
  for (let i = 0; i < k; i++) noHit *= Math.max(0, candidates.length - relevant - i) / (candidates.length - i);
  random.hit += 1 - noHit;
  random.precision += (k * relevant / candidates.length) / 3;
  random.recommends += Number(k > 0);
}
console.log(JSON.stringify({
  observations: snapshot.observations.length, knownEcoregion: rows.length, eligibleQueries: cases.length,
  metrics: Object.fromEntries([...metrics].map(([key, totals]) => [key,
    Object.fromEntries(Object.entries(totals).map(([metric, value]) => [metric, cases.length ? value / cases.length : null])),
  ])),
}, null, 2));
