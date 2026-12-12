import { createApp } from './app.ts';
import { replayOrigin, serveReplay } from './replay.ts';
import { LiveFeed, pollINaturalist } from './live.ts';
import { storyContentResponse, storyResponse } from './stories.ts';
import { galleryResponse } from './gallery.ts';
import { loadDataset, validatePreviewInputs } from './dataset.ts';
import { countryCoverage } from './countries.ts';

// Yeni paket açıkça seçilir; eksik veri durumunda demo veya eski girdiye dönülmez.
const args = Deno.args;
const packaged = args[0] === '--dataset-dir';
const checkOnly = packaged && args[2] === '--check';
if (packaged ? (!args[1]?.startsWith('/') || args[1] === '/' || args.length !== (checkOnly ? 3 : 2)) : (args.length !== 1 || args[0].startsWith('-'))) {
  throw new Error('Usage: preview.ts --dataset-dir /absolute/private/dataset [--check]');
}
const readJson = async (path: string | URL) => JSON.parse(await Deno.readTextFile(path));
const loaded = packaged
  ? await loadDataset(name => Deno.readFile(`${args[1].replace(/\/+$/, '')}/${name}`))
  // Tarihsel review profili için açık eski argüman; statik JSON importu yok.
  : validatePreviewInputs(await readJson(args[0]), await readJson(new URL('../../data/story/name-origins.candidate.json', import.meta.url)), await readJson(new URL('../../data/story/gallery.candidate.json', import.meta.url)));
const { snapshot, stories, gallery } = loaded;
if (checkOnly) {
  console.log(JSON.stringify({status:loaded.status, species:snapshot.species.length, observations:snapshot.observations.length, stories:stories.items.length, gallery:gallery.items.length}));
  Deno.exit(0);
}
const app = createApp(snapshot);
const coverage = countryCoverage(snapshot.observations);
const values = (items: Array<string | null>) => [...new Set(items.filter((x): x is string => !!x))].sort();
const filters = [
  ...values(snapshot.observations.map(o => o.continent)).map(value => ({ kind: 'continent', value, label: value })),
  ...coverage.items.filter(item => item.observationCount > 0)
    .map(item => ({ kind: 'country', value: item.iso2, label: `${item.displayNameEn} (${item.observationCount})` })),
  { kind: 'country', value: '__unknown__', label: 'Unknown / unresolved country' },
  { kind: 'country-unknown-count', value: String(coverage.unknownCountryObservations), label: 'Unknown or unresolved country observations' },
  ...values(snapshot.observations.map(o => o.biome)).map(value => ({ kind: 'biome', value, label: value })),
  ...[...new Set(snapshot.observations.map(o => o.observationMonth).filter((x): x is number => x !== null))].sort((a,b) => a-b)
    .map(month => ({ kind: 'month', value: String(month), label: new Date(Date.UTC(2026, month-1, 1)).toLocaleString('en', {month:'long', timeZone:'UTC'}) })),
  ...snapshot.species.map(s => ({kind:'species', value:s.id, label:s.scientificName})).sort((a,b) => a.label.localeCompare(b.label)),
  { kind: 'manifest', value: snapshot.manifest.dataVersion, label: 'Local candidate — not publication approved' },
  { kind: 'package-status', value: loaded.status, label: 'Local candidate — not publication approved' },
];
// Some local smoke tasks run with no environment permission.
const env = (name: string) => {
  try { return Deno.env.get(name); } catch (error) {
    if (error instanceof Deno.errors.NotCapable) return undefined;
    throw error;
  }
};
const port = env('BLOOMATLAS_GRAFANA_PORT');
if (port && (!/^\d{1,5}$/.test(port) || Number(port) < 1 || Number(port) > 65535)) throw new Error('Invalid Grafana port');
const allowedOrigins = new Set(port ? [`http://localhost:${port}`, `http://127.0.0.1:${port}`] : []);
const taxonIds = [...new Set(snapshot.species.flatMap((species) => species.sources.flatMap(({ url }) => {
  const id = /^https:\/\/www\.inaturalist\.org\/taxa\/(\d+)$/.exec(url)?.[1];
  return id ? [id] : [];
})))];
const live = env('BLOOMATLAS_LIVE') === '1' && taxonIds.length > 0
  ? new LiveFeed((since, signal) => pollINaturalist(taxonIds, since, signal))
  : undefined;
const shutdown = new AbortController();
if (live) {
  const stop = () => { live.stop(); shutdown.abort(); };
  Deno.addSignalListener('SIGTERM', stop);
  Deno.addSignalListener('SIGINT', stop);
  live.start();
}
const apiHost = env('BLOOMATLAS_API_HOST') ?? '0.0.0.0';
if (apiHost !== '0.0.0.0' && apiHost !== '127.0.0.1') throw new Error('Invalid API host');
Deno.serve({hostname:apiHost, port:8000, signal:shutdown.signal}, request => {
  const galleryResult = galleryResponse(request, gallery);
  if (galleryResult) { return galleryResult; }
  const story = storyResponse(request, stories);
  if (story) { return story; }
  const storyContent = storyContentResponse(request, stories);
  if (storyContent) { return storyContent; }
  const pathname = new URL(request.url).pathname;
  if (pathname === '/v1/replay') {
    return serveReplay(request, snapshot.observations, (origin) => port ? !!origin && allowedOrigins.has(origin) : replayOrigin(origin));
  }
  if (pathname === '/v1/live') {
    return live?.connect(request, allowedOrigins) ?? new Response('Live feed disabled', { status: 404 });
  }
  // Aynı DataFrame sorgusu filtre seçeneklerini ve aday sürüm bilgisini getirir.
  if (request.method === 'GET' && pathname === '/v1/preview-options') {
    return Response.json({ status: loaded.status, items: filters }, {headers:{'Cache-Control':'no-store'}});
  }
  return app(request);
});
