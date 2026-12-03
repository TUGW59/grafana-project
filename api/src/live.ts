type Update = { id: number; updatedAt: string; createdAt: string };
type Provider = (since: string | undefined, signal: AbortSignal) => Promise<Update[]>;
type LiveBatch = { id: string; at: string; added: number; updated: number };
type ProviderRow = {
  id?: number;
  obscured?: unknown;
  geoprivacy?: unknown;
  taxon_geoprivacy?: unknown;
  quality_grade?: unknown;
  captive?: unknown;
  license_code?: unknown;
  updated_at?: unknown;
  created_at?: unknown;
};

const INTERVAL = 60_000;
const LOOKBACK = 120_000;
const STALE_AFTER = INTERVAL * 3;

// The provider adapter reduces each record to internal identity and timestamps.
export async function pollINaturalist(
  taxonIds: readonly string[], since: string | undefined, signal: AbortSignal, fetchPage = fetch,
): Promise<Update[]> {
  const url = new URL('https://api.inaturalist.org/v1/observations');
  for (const [key, value] of Object.entries({
    taxon_id: taxonIds.join(','), quality_grade: 'research', captive: 'false', geo: 'true',
    license: 'cc0,cc-by', order_by: 'updated_at', order: 'desc', per_page: '100',
  })) url.searchParams.set(key, value);
  if (since) url.searchParams.set('updated_since', since);
  const response = await fetchPage(url, {
    headers: { Accept: 'application/json', 'User-Agent': 'BloomAtlas-Student-Project/1.0' },
    signal, redirect: 'error',
  });
  if (!response.ok) throw new Error('iNaturalist request failed');
  const payload = await response.json();
  if (!Array.isArray(payload?.results) || payload.results.length > 100) throw new Error('Invalid provider response');
  // Protect the cursor from silently crossing an uninspected part of the feed.
  if (since && payload.results.length === 100) throw new Error('Provider window reached its result limit');
  return payload.results.flatMap((row: ProviderRow | null) => {
    if (!row || typeof row.id !== 'number' || !Number.isSafeInteger(row.id) || row.id < 1 || row.obscured !== false
      || (row.geoprivacy != null && row.geoprivacy !== 'open')
      || (row.taxon_geoprivacy != null && row.taxon_geoprivacy !== 'open')
      || row.quality_grade !== 'research' || row.captive !== false || (row.license_code !== 'cc0' && row.license_code !== 'cc-by')
      || typeof row.updated_at !== 'string' || typeof row.created_at !== 'string'
      || !Number.isFinite(Date.parse(row.updated_at)) || !Number.isFinite(Date.parse(row.created_at))) return [];
    return [{ id: row.id, updatedAt: new Date(row.updated_at).toISOString(), createdAt: new Date(row.created_at).toISOString() }];
  });
}

export class LiveFeed {
  private readonly sockets = new Set<WebSocket>();
  private readonly seen = new Map<number, string>();
  private readonly recent: LiveBatch[] = [];
  private readonly stopController = new AbortController();
  private timer?: ReturnType<typeof setTimeout>;
  private lastSuccess?: number;
  private failures = 0;
  private total = 0;

  constructor(private readonly provider: Provider, private readonly now = Date.now) {}

  snapshot() {
    return {
      type: 'live-status',
      status: this.failures > 0 || (this.lastSuccess !== undefined && this.now() - this.lastSuccess > STALE_AFTER)
        ? 'stale' : this.lastSuccess !== undefined ? 'live' : 'connecting',
      provider: 'iNaturalist',
      lastSuccessfulFetch: this.lastSuccess === undefined ? null : new Date(this.lastSuccess).toISOString(),
      total: this.total,
      recent: [...this.recent],
    };
  }

  async poll() {
    const started = this.now();
    // After a sustained outage establish a fresh baseline instead of calling old unseen activity live.
    const previous = this.lastSuccess !== undefined && started - this.lastSuccess < 10 * INTERVAL ? this.lastSuccess : undefined;
    try {
      const signal = AbortSignal.any([this.stopController.signal, AbortSignal.timeout(12_000)]);
      const rows = await this.provider(previous === undefined ? undefined : new Date(previous - LOOKBACK).toISOString(), signal);
      if (signal.aborted) return;
      let added = 0;
      let updated = 0;
      if (previous === undefined) this.seen.clear();
      const latest = new Map<number, Update>();
      for (const row of rows) {
        const previousRow = latest.get(row.id);
        if (!previousRow || previousRow.updatedAt < row.updatedAt) latest.set(row.id, row);
      }
      for (const row of latest.values()) {
        if (Date.parse(row.updatedAt) > started + LOOKBACK) continue;
        const old = this.seen.get(row.id);
        if (old && old >= row.updatedAt) continue;
        this.seen.set(row.id, row.updatedAt);
        if (previous === undefined || Date.parse(row.updatedAt) <= previous) continue;
        if (!old && Date.parse(row.createdAt) > previous) added++;
        else updated++;
      }
      for (const [id, timestamp] of this.seen) {
        if (Date.parse(timestamp) < started - 10 * INTERVAL) this.seen.delete(id);
      }
      if (added + updated > 0) {
        this.recent.unshift({ id: crypto.randomUUID(), at: new Date(started).toISOString(), added, updated });
        this.recent.splice(24);
        this.total += added + updated;
      }
      this.lastSuccess = started;
      this.failures = 0;
    } catch {
      if (this.stopController.signal.aborted) return;
      this.failures++;
    }
    const status = JSON.stringify(this.snapshot());
    for (const socket of this.sockets) {
      if (socket.readyState !== WebSocket.OPEN) continue;
      if (socket.bufferedAmount > 32_768) socket.close(1013, 'Client too slow');
      else {
        try { socket.send(status); } catch { socket.close(); }
      }
    }
  }

  start() {
    const run = async () => {
      await this.poll();
      if (!this.stopController.signal.aborted) {
        this.timer = setTimeout(run, INTERVAL * Math.min(2 ** this.failures, 8));
      }
    };
    this.timer = setTimeout(run, 0);
  }

  stop() {
    this.stopController.abort();
    clearTimeout(this.timer);
    for (const socket of this.sockets) socket.close(1001, 'Server shutting down');
    this.sockets.clear();
  }

  connect(request: Request, allowedOrigins: ReadonlySet<string>): Response {
    const origin = request.headers.get('origin');
    if (request.method !== 'GET' || !origin || !allowedOrigins.has(origin)) return new Response('Forbidden', { status: 403 });
    if (request.headers.get('upgrade')?.toLowerCase() !== 'websocket') return new Response('WebSocket required', { status: 426 });
    if (this.sockets.size >= 16) return new Response('Connection limit reached', { status: 429 });
    const { socket, response } = Deno.upgradeWebSocket(request, { idleTimeout: 45 });
    this.sockets.add(socket);
    const remove = () => { this.sockets.delete(socket); };
    socket.onopen = () => socket.send(JSON.stringify(this.snapshot()));
    socket.onmessage = () => socket.close(1008, 'Read only');
    socket.onclose = remove;
    socket.onerror = remove;
    return response;
  }
}
