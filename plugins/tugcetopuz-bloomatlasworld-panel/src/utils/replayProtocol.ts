// İstemci yalnız izinli yerel önizleme port çiftlerine ve mevcut filtre kimliklerine bağlanır.
export function replayUrl(host: string, ids: string[], offset: number): string | undefined {
  const match = /^(127\.0\.0\.1|localhost):(3400|3500)$/.exec(host);
  if (!match || !ids.length || ids.length > 200 || new Set(ids).size !== ids.length || !Number.isInteger(offset) || offset < 0 || offset > ids.length) { return undefined; }
  const apiPort = match[2] === '3400' ? 18183 : 18184;
  const url = new URL(`ws://${match[1]}:${apiPort}/v1/replay`);
  ids.forEach(id => url.searchParams.append('id', id));
  url.searchParams.set('offset', String(offset));
  return url.toString();
}
export function readReplay(raw: unknown, ids: string[], previous: string[]): { type: 'complete' } | { type: 'observation'; id: string } | undefined {
  if (typeof raw !== 'string') { return undefined; }
  try {
    const event = JSON.parse(raw);
    if (!event || event.total !== ids.length) { return undefined; }
    if (event.type === 'complete' && previous.length === ids.length) { return { type: 'complete' }; }
    if (event.type === 'observation' && typeof event.id === 'string' && event.sequence === previous.length + 1 && ids.includes(event.id) && !previous.includes(event.id)) { return { type: 'observation', id: event.id }; }
  } catch { return undefined; }
  return undefined;
}
