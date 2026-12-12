const fs = require('node:fs');
const path = require('node:path');

const mode = process.env.BLOOMATLAS_DASHBOARD_DATASOURCE ?? 'custom';
if (!['infinity', 'custom'].includes(mode)) {
  throw new Error('BLOOMATLAS_DASHBOARD_DATASOURCE must be infinity or custom');
}

const [source, destination] = process.argv.slice(2);
const datasource = { type: 'tugcetopuz-bloomatlasdata-datasource', uid: 'bloomatlas-custom' };
const routes = new Map([
  ['/v1/observations', 'observations'],
  ['/v1/species', 'species'],
  ['/v1/preview-options', 'options'],
  ['/v1/stories', 'stories'],
  ['/v1/gallery', 'gallery'],
  ['/v1/country-coverage', 'country-coverage'],
]);

fs.cpSync(source, destination, { recursive: true });
const apiPort = Number(process.env.BLOOMATLAS_API_PORT ?? '18183');
const live = process.env.BLOOMATLAS_LIVE === '1';
if (!Number.isInteger(apiPort) || apiPort < 1 || apiPort > 65535) { throw new Error('Invalid BloomAtlas API port'); }
for (const file of ['world-explorer.json', 'flower-story.json']) {
  const output = path.join(destination, file);
  const dashboard = JSON.parse(fs.readFileSync(output, 'utf8'));
  for (const panel of dashboard.panels) {
    if (panel.type === 'tugcetopuz-bloomatlasworld-panel') {
      panel.options = { ...panel.options, apiPort, showLive: live };
    }
    if (mode !== 'custom') { continue; }
    if (panel.datasource?.uid !== 'bloomatlas-infinity') { continue; }
    panel.datasource = datasource;
    panel.targets = panel.targets.map(({ url, refId, hide }) => {
      const endpoint = new URL(url);
      const queryType = routes.get(endpoint.pathname);
      if (!queryType) { throw new Error(`Unknown BloomAtlas route in ${file}: ${endpoint.pathname}`); }
      const params = Object.fromEntries([...endpoint.searchParams].filter(([key]) => key !== 'includeTotal').map(([key, value]) => [
        key,
        value.replace(/:percentencode(?=\})/g, ''),
      ]));
      const allPages = queryType === 'species' || queryType === 'observations';
      return { datasource, refId, hide, queryType, allPages, ...params };
    });
  }
  fs.writeFileSync(output, JSON.stringify(dashboard, null, 2) + '\n');
}
