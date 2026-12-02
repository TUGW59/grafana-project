import { getBackendSrv } from '@grafana/runtime';
import { endpointFor, validatedParams } from './queryParams';
import type { BloomAtlasQuery } from '../types';


export type Fetcher = (url: string) => Promise<unknown>;

export class BloomAtlasClient {
  constructor(private readonly baseUrl: string, private readonly fetcher: Fetcher = async (url) => {
    const response = await getBackendSrv().fetch<unknown>({ url, method: 'GET', showErrorAlert: false }).toPromise();
    if (!response) { throw new Error('Empty proxy response'); }
    return response.data;
  }) {}

  private route(path: string): string {
    if (!this.baseUrl) { throw new Error('Missing Grafana datasource proxy URL'); }
    return `${this.baseUrl.replace(/\/+$/, '')}/bloomatlas${path}`;
  }

  async request(query: BloomAtlasQuery, resolve?: (value: string) => string): Promise<unknown> {
    const params = validatedParams(query, resolve);
    const suffix = params.size ? `?${params.toString()}` : '';
    return this.fetcher(this.route(`${endpointFor(query.queryType)}${suffix}`));
  }

  async health(): Promise<unknown> {
    return this.fetcher(this.route('/health'));
  }
}
