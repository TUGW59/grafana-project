#!/usr/bin/env node
const fs = require('node:fs');
const path = require('node:path');
const plugin = path.resolve(__dirname, '../../plugins/samirapordugan-bloomatlasstory-panel');
const ts = require(path.join(plugin, 'node_modules/typescript'));
require.extensions['.ts'] = (module, filename) => module._compile(
  ts.transpileModule(fs.readFileSync(filename, 'utf8'), {
    compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS},
  }).outputText, filename,
);
const { atlasBotanicalProfiles: catalog } = require(path.join(plugin, 'src/data/botanicalProfiles.ts'));
const { oracleWeights } = require(path.join(plugin, 'src/utils/bloomOracle.ts'));
const { benchmark } = require(path.join(plugin, 'src/utils/oracleBenchmark.ts'));
const queryIds = catalog.map(row => row.id);
const full = benchmark(catalog, queryIds);
const variants = Object.fromEntries(Object.keys(oracleWeights).map(feature => [
  `without ${feature}`, benchmark(catalog, queryIds, {...oracleWeights, [feature]: 0}).weighted,
]));
variants['lower family weight'] = benchmark(catalog, queryIds, {...oracleWeights, family: 1}).weighted;
console.log(JSON.stringify({
  profiles: catalog.length, eligible: full.queryCount, full: full.weighted, baseline: full.baseline, variants,
  knownFeatureProfiles: {
    family: catalog.filter(profile => profile.family).length,
    growth: catalog.filter(profile => profile.growthForm).length,
    climate: catalog.filter(profile => profile.climate).length,
    region: catalog.filter(profile => profile.nativeRegions.length).length,
  },
}, null, 2));
