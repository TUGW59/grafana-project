import {
  DataSourceApi,
  type DataQueryRequest,
  type DataQueryResponse,
  type DataSourceInstanceSettings,
  type TestDataSourceResponse,
} from '@grafana/data';
import { getTemplateSrv } from '@grafana/runtime';
import { Observable } from 'rxjs';
import { BloomAtlasClient } from './api/client';
import { rowsToFrame } from './frames/toFrame';
import type { BloomAtlasDataSourceOptions, BloomAtlasQuery } from './types';

export class DataSource extends DataSourceApi<BloomAtlasQuery, BloomAtlasDataSourceOptions> {
  constructor(
    instanceSettings: DataSourceInstanceSettings<BloomAtlasDataSourceOptions>,
    private readonly client = new BloomAtlasClient(instanceSettings.url ?? '')
  ) {
    super(instanceSettings);
  }

  getDefaultQuery(): Partial<BloomAtlasQuery> {
    return { queryType: 'observations', limit: 200 };
  }

  query(request: DataQueryRequest<BloomAtlasQuery>): Observable<DataQueryResponse> {
    const resolve = (value: string) => getTemplateSrv().replace(value, request.scopedVars, 'raw');
    const visible = request.targets.filter((target) => !target.hide);
    return new Observable((subscriber) => {
      const controller = new AbortController();
      Promise.all(
        visible.map(async (target) => {
          const queryType = target.queryType ?? 'observations';
          return rowsToFrame(
            queryType,
            target.refId,
            await this.client.request({ ...target, queryType }, resolve, controller.signal)
          );
        })
      ).then(
        (data) => {
          subscriber.next({ data });
          subscriber.complete();
        },
        (error: unknown) => subscriber.error(error)
      );
      return () => controller.abort();
    });
  }

  async testDatasource(): Promise<TestDataSourceResponse> {
    try {
      const health = await this.client.health();
      if (
        !health ||
        typeof health !== 'object' ||
        !('status' in health) ||
        health.status !== 'ok' ||
        !('service' in health) ||
        health.service !== 'bloomatlas-api' ||
        !('dataVersion' in health) ||
        typeof health.dataVersion !== 'string' ||
        !health.dataVersion.trim()
      ) {
        throw new Error('Invalid BloomAtlas API health response');
      }
      return { status: 'success', message: 'BloomAtlas API health response received' };
    } catch (error) {
      return { status: 'error', message: error instanceof Error ? error.message : 'BloomAtlas API unavailable' };
    }
  }
}
