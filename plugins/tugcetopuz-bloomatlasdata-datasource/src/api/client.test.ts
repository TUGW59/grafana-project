import { BloomAtlasClient } from './client';
import { DataSource } from '../datasource';
import type { DataSourceInstanceSettings } from '@grafana/data';
import type { BloomAtlasDataSourceOptions } from '../types';

jest.mock('@grafana/runtime', () => ({
  getBackendSrv: jest.fn(),
  getTemplateSrv: () => ({ replace: (value: string) => value }),
}));

const base = '/api/datasources/proxy/uid/bloomatlas-custom';
const settings = { url: base } as DataSourceInstanceSettings<BloomAtlasDataSourceOptions>;

describe('BloomAtlas proxy and health', () => {
  it('uses the instance route and encodes resolved variables once', async () => {
    const fetcher = jest.fn(async (_url: string) => ({ items: [] }));
    const client = new BloomAtlasClient(base + '/', fetcher);
    await client.request({ refId: 'A', queryType: 'observations', biome: '$biome', month: '$month' }, (v) =>
      v === '$biome' ? 'A & B' : '__all__'
    );
    expect(fetcher).toHaveBeenCalledWith(base + '/bloomatlas/v1/observations?biome=A+%26+B');
  });
  it('uses health route and rejects empty proxy URL', async () => {
    const fetcher = jest.fn(async (_url: string) => ({}));
    await new BloomAtlasClient(base, fetcher).health();
    expect(fetcher).toHaveBeenCalledWith(base + '/bloomatlas/health');
    await expect(new BloomAtlasClient('', fetcher).health()).rejects.toThrow('Missing');
  });
  it('reports success only for the expected healthy API', async () => {
    const healthy = new DataSource(
      settings,
      new BloomAtlasClient(base, async () => ({
        status: 'ok',
        service: 'bloomatlas-api',
        dataVersion: 'candidate-test',
      }))
    );
    expect((await healthy.testDatasource()).status).toBe('success');
    for (const bad of [
      {},
      { status: 'stale', service: 'bloomatlas-api', dataVersion: 'x' },
      { status: 'ok', service: 'other', dataVersion: 'x' },
      { status: 'ok', service: 'bloomatlas-api', dataVersion: '' },
    ]) {
      const ds = new DataSource(settings, new BloomAtlasClient(base, async () => bad));
      expect((await ds.testDatasource()).status).toBe('error');
    }
  });
  it('reports proxy failures as errors', async () => {
    const ds = new DataSource(
      settings,
      new BloomAtlasClient(base, async () => {
        throw new Error('offline');
      })
    );
    expect((await ds.testDatasource()).status).toBe('error');
  });
});

const all = { queryType: 'observations', refId: 'A', allPages: true } as const;

function fixturePage(url: string, total: number) {
  const params = new URL(url, 'http://localhost').searchParams;
  const offset = Number(params.get('offset'));
  const limit = Number(params.get('limit'));
  return {
    total,
    offset,
    limit,
    dataVersion: 'candidate-test',
    items: Array.from(
      {
        length: Math.min(limit, total - offset),
      },
      (_, i) => ({ id: `test-${offset + i}` })
    ),
  };
}

it.each([0, 1, 199, 200, 201, 300, 600, 1000])('loads %i unique matching rows using bounded pages', async (total) => {
  const fetcher = jest.fn(async (url: string) => fixturePage(url, total));
  const client = new BloomAtlasClient(base, fetcher);
  const response = await client.request(all);
  expect(response).toMatchObject({
    total,
    items: Array.from({ length: total }, (_, i) => ({ id: `test-${i}`, matchingTotal: total })),
  });
  expect(fetcher).toHaveBeenCalledTimes(Math.max(1, Math.ceil(total / 200)));
});

it.each(['version', 'duplicate', 'short', 'cap'])(
  'rejects %s results instead of returning partial data',
  async (fault) => {
    const client = new BloomAtlasClient(base, async (url) => {
      const page = fixturePage(url, fault === 'cap' ? 2001 : 201);
      if (page.offset > 0) {
        if (fault === 'version') {
          page.dataVersion = 'candidate-other';
        }
        if (fault === 'duplicate') {
          page.items[0].id = 'test-0';
        }
        if (fault === 'short') {
          page.items = [];
        }
      }
      return page;
    });
    await expect(client.request(all)).rejects.toThrow();
  }
);

it('stops paging when a request is cancelled', async () => {
  const controller = new AbortController();
  const fetcher = jest.fn(async (url: string) => {
    controller.abort();
    return fixturePage(url, 201);
  });
  await expect(new BloomAtlasClient(base, fetcher).request(all, undefined, controller.signal)).rejects.toThrow();
  expect(fetcher).toHaveBeenCalledTimes(1);
});
