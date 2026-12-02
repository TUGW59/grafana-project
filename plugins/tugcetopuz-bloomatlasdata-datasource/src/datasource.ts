import { DataSourceApi, type DataQueryRequest, type DataQueryResponse, type DataSourceInstanceSettings, type TestDataSourceResponse } from '@grafana/data';
import { getTemplateSrv } from '@grafana/runtime';
import { BloomAtlasClient } from './api/client';
import { rowsToFrame } from './frames/toFrame';
import type { BloomAtlasDataSourceOptions, BloomAtlasQuery } from './types';

export class DataSource extends DataSourceApi<BloomAtlasQuery, BloomAtlasDataSourceOptions> {
  constructor(instanceSettings: DataSourceInstanceSettings<BloomAtlasDataSourceOptions>, private readonly client = new BloomAtlasClient(instanceSettings.url ?? '')) { super(instanceSettings); }

  getDefaultQuery(): Partial<BloomAtlasQuery> { return { queryType: 'observations', limit: 200 }; }

  async query(request: DataQueryRequest<BloomAtlasQuery>): Promise<DataQueryResponse> {
    const resolve = (value: string) => getTemplateSrv().replace(value, request.scopedVars, 'raw');
    const visible = request.targets.filter((target) => !target.hide);
    const data = await Promise.all(visible.map(async (target) => rowsToFrame(target.queryType ?? 'observations', target.refId, await this.client.request({ ...target, queryType: target.queryType ?? 'observations' }, resolve))));
    return { data };
  }

  async testDatasource(): Promise<TestDataSourceResponse> {
    try {
      const health = await this.client.health();
      if (!health || typeof health !== 'object' || !('status' in health) || health.status !== 'ok' || !('service' in health) || health.service !== 'bloomatlas-api' || !('dataVersion' in health) || typeof health.dataVersion !== 'string' || !health.dataVersion.trim()) { throw new Error('Invalid BloomAtlas API health response'); }
      return { status: 'success', message: 'BloomAtlas API health response received' };
    } catch (error) {
      return { status: 'error', message: error instanceof Error ? error.message : 'BloomAtlas API unavailable' };
    }
  }
}
