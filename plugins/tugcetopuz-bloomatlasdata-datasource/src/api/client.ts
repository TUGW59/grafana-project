import { getBackendSrv } from '@grafana/runtime';
import { firstValueFrom, fromEvent, takeUntil, timeout } from 'rxjs';
import { endpointFor, validatedParams } from './queryParams';
import type { BloomAtlasQuery } from '../types';

export type Fetcher = (url: string, signal?: AbortSignal) => Promise<unknown>;

const MAX_ROWS = 2000;
const PAGE_SIZE = 200;

export class BloomAtlasClient {
  constructor(
    private readonly baseUrl: string,
    private readonly fetcher: Fetcher = async (url, signal) => {
      signal?.throwIfAborted();
      const request = getBackendSrv()
        .fetch<unknown>({ url, method: 'GET', showErrorAlert: false })
        .pipe(timeout(15000));
      const response = await firstValueFrom(signal ? request.pipe(takeUntil(fromEvent(signal, 'abort'))) : request);
      return response.data;
    }
  ) {}

  private route(path: string): string {
    if (!this.baseUrl) {
      throw new Error('Missing Grafana datasource proxy URL');
    }
    return `${this.baseUrl.replace(/\/+$/, '')}/bloomatlas${path}`;
  }

  async request(query: BloomAtlasQuery, resolve?: (value: string) => string, signal?: AbortSignal): Promise<unknown> {
    const params = validatedParams(query, resolve);
    const endpoint = endpointFor(query.queryType);
    const fetchPage = () => {
      signal?.throwIfAborted();
      const suffix = params.size ? `?${params.toString()}` : '';
      const url = this.route(`${endpoint}${suffix}`);
      return signal ? this.fetcher(url, signal) : this.fetcher(url);
    };
    if (!query.allPages || !['species', 'observations'].includes(query.queryType)) {
      return fetchPage();
    }
    if (query.offset) {
      throw new Error('Full results require offset zero');
    }
    const items: Array<Record<string, unknown>> = [];
    const ids = new Set<string>();
    let dataVersion: string | undefined;
    let total = 0;
    params.set('limit', String(PAGE_SIZE));
    do {
      const offset = items.length;
      params.set('offset', String(offset));
      const page = (await fetchPage()) as {
        dataVersion?: unknown;
        total?: unknown;
        items?: unknown;
        offset?: unknown;
        limit?: unknown;
      } | null;
      signal?.throwIfAborted();
      if (
        !page ||
        typeof page.dataVersion !== 'string' ||
        !page.dataVersion ||
        typeof page.total !== 'number' ||
        !Number.isSafeInteger(page.total) ||
        page.total < offset ||
        page.total > MAX_ROWS ||
        page.offset !== offset ||
        page.limit !== PAGE_SIZE ||
        !Array.isArray(page.items) ||
        page.items.length !== Math.min(PAGE_SIZE, page.total - offset) ||
        (dataVersion !== undefined && (dataVersion !== page.dataVersion || total !== page.total))
      ) {
        throw new Error('Invalid or changed BloomAtlas result set');
      }
      dataVersion = page.dataVersion;
      total = page.total;
      for (const row of page.items) {
        if (!row || typeof row.id !== 'string' || !row.id || ids.has(row.id)) {
          throw new Error('Missing or duplicate BloomAtlas row ID');
        }
        ids.add(row.id);
        items.push(query.queryType === 'observations' ? { ...row, matchingTotal: total } : row);
      }
    } while (items.length < total);
    return { items, total, dataVersion };
  }

  async health(): Promise<unknown> {
    return this.fetcher(this.route('/health'));
  }
}
