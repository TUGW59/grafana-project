import React from 'react';
import type { DataSourcePluginOptionsEditorProps } from '@grafana/data';
import { Alert } from '@grafana/ui';
import type { BloomAtlasDataSourceOptions } from '../types';

export function ConfigEditor(_: DataSourcePluginOptionsEditorProps<BloomAtlasDataSourceOptions>) {
  return (
    <Alert title="Fixed BloomAtlas API route" severity="info">
      This datasource has no editable URL, credential, or token. It only requests the plugin proxy route to the isolated
      BloomAtlas API.
    </Alert>
  );
}
