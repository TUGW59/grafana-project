import { LiveFeed, pollINaturalist } from '../src/live.ts';

function expect(condition: boolean, message: string) {
  if (!condition) throw new Error(message);
}

Deno.test('live baseline, updates, deduplication, stale state and privacy', async () => {
  let clock = Date.parse('2026-12-03T12:00:00Z');
  const stamp = (delta = 0) => new Date(clock + delta).toISOString();
  const row = (id: number, updatedAt: string, createdAt = updatedAt) => ({
    id, updatedAt, createdAt, latitude: 22, observer: 'private',
  });
  const first = row(76234, stamp(-5000));
  let batch = [first];
  let fail = false;
  const feed = new LiveFeed(() => fail ? Promise.reject(new Error('upstream')) : Promise.resolve(batch), () => clock);

  expect(feed.snapshot().status === 'connecting', 'initial state');
  await feed.poll();
  expect(feed.snapshot().total === 0 && feed.snapshot().status === 'live', 'baseline announced as live activity');
  clock += 60_000;
  batch = [row(12345, stamp(-1000)), row(first.id, stamp(-2000), first.createdAt), first];
  await feed.poll();
  const status = feed.snapshot();
  expect(status.total === 2 && status.recent[0].added === 1 && status.recent[0].updated === 1, 'wrong aggregate');
  expect(Object.keys(status.recent[0]).sort().join(',') === 'added,at,id,updated', 'private metadata in response');
  expect(/^[a-f0-9-]{36}$/.test(status.recent[0].id), 'event ID is not opaque');
  clock += 60_000;
  await feed.poll();
  expect(feed.snapshot().total === 2, 'duplicate events');
  fail = true;
  await feed.poll();
  expect(feed.snapshot().status === 'stale' && feed.snapshot().total === 2, 'failure removed good state');
  expect(feed.connect(new Request('http://localhost/v1/live', {headers:{Origin:'https://invalid.example'}}), new Set()).status === 403, 'origin bypass');
  feed.stop();
});

Deno.test('provider accepts only public, eligible updates and prunes internal metadata', async () => {
  const time = '2026-12-03T12:01:00Z';
  const row = { id: 1, updated_at: time, created_at: time, obscured: false, quality_grade: 'research',
    captive: false, license_code: 'cc-by', private_location: 'restricted', user: { name: 'Source observer' } };
  const result = await pollINaturalist(['12', '34'], time, new AbortController().signal, (url, options) => {
    const request = new URL(String(url));
    expect(request.searchParams.get('taxon_id') === '12,34' && request.searchParams.get('updated_since') === time, 'query scope');
    expect(options?.redirect === 'error' && !!options?.signal, 'upstream request guards');
    return Promise.resolve(Response.json({results: [
      row, { ...row, id: 2, obscured: true }, { ...row, id: 3, taxon_geoprivacy: 'private' },
      { ...row, id: 4, license_code: 'cc-by-nc' }, { ...row, id: 5, captive: true },
    ]}));
  });
  expect(result.length === 1 && result[0].id === 1, 'restricted provider entry accepted');
  expect(Object.keys(result[0]).sort().join(',') === 'createdAt,id,updatedAt', 'unexpected provider data retained');
});
