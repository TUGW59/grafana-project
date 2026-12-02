import type { DataQuery, DataSourceJsonData } from '@grafana/data';

export type QueryType = 'observations' | 'species' | 'options' | 'stories' | 'gallery';

export interface BloomAtlasQuery extends DataQuery {
  queryType: QueryType;
  continent?: string;
  biome?: string;
  month?: string;
  speciesId?: string;
  limit?: number;
  offset?: number;
}

export interface BloomAtlasDataSourceOptions extends DataSourceJsonData {}
