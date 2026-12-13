import { DataSourcePlugin } from '@grafana/data';
import { ConfigEditor } from './components/ConfigEditor';
import { QueryEditor } from './components/QueryEditor';
import { DataSource } from './datasource';
import type { BloomAtlasDataSourceOptions, BloomAtlasQuery } from './types';

export const plugin = new DataSourcePlugin<DataSource, BloomAtlasQuery, BloomAtlasDataSourceOptions>(DataSource)
  .setConfigEditor(ConfigEditor)
  .setQueryEditor(QueryEditor);
