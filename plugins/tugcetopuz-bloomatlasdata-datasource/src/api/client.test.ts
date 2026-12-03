import { BloomAtlasClient } from './client';
import { DataSource } from '../datasource';
import type { DataSourceInstanceSettings } from '@grafana/data';
import type { BloomAtlasDataSourceOptions } from '../types';

jest.mock('@grafana/runtime', () => ({ getBackendSrv: jest.fn(), getTemplateSrv: () => ({ replace: (value: string) => value }) }));

const base = '/api/datasources/proxy/uid/bloomatlas-custom';
const settings = { url: base } as DataSourceInstanceSettings<BloomAtlasDataSourceOptions>;

describe('BloomAtlas proxy and health', () => {
  it('uses the instance route and encodes resolved variables once', async () => {
    const fetcher = jest.fn(async (_url: string) => ({ items: [] }));
    const client = new BloomAtlasClient(base + '/', fetcher);
    await client.request({ refId: 'A', queryType: 'observations', biome: '$biome', month: '$month' }, (v) => v === '$biome' ? 'A & B' : '__all__');
    expect(fetcher).toHaveBeenCalledWith(base + '/bloomatlas/v1/observations?biome=A+%26+B');
  });
  it('uses health route and rejects empty proxy URL', async () => {
    const fetcher = jest.fn(async (_url: string) => ({}));
    await new BloomAtlasClient(base, fetcher).health();
    expect(fetcher).toHaveBeenCalledWith(base + '/bloomatlas/health');
    await expect(new BloomAtlasClient('', fetcher).health()).rejects.toThrow('Missing');
  });
  it('reports success only for the expected healthy API', async () => {
    const healthy = new DataSource(settings, new BloomAtlasClient(base, async () => ({ status: 'ok', service: 'bloomatlas-api', dataVersion: 'candidate-test' })));
    expect((await healthy.testDatasource()).status).toBe('success');
    for (const bad of [{}, { status: 'stale', service: 'bloomatlas-api', dataVersion: 'x' }, { status: 'ok', service: 'other', dataVersion: 'x' }, { status: 'ok', service: 'bloomatlas-api', dataVersion: '' }]) {
      const ds = new DataSource(settings, new BloomAtlasClient(base, async () => bad));
      expect((await ds.testDatasource()).status).toBe('error');
    }
  });
  it('reports proxy failures as errors', async () => {
    const ds = new DataSource(settings, new BloomAtlasClient(base, async () => { throw new Error('offline'); }));
    expect((await ds.testDatasource()).status).toBe('error');
  });
});
