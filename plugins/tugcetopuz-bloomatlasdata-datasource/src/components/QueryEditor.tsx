import React from 'react';
import type { QueryEditorProps } from '@grafana/data';
import { InlineField, Input, Select } from '@grafana/ui';
import type { DataSource } from '../datasource';
import type { BloomAtlasDataSourceOptions, BloomAtlasQuery, QueryType } from '../types';

const choices = (['observations', 'species', 'options', 'stories', 'gallery', 'country-coverage'] as QueryType[]).map(
  (value) => ({ label: value, value })
);
export function QueryEditor({
  query,
  onChange,
  onRunQuery,
}: QueryEditorProps<DataSource, BloomAtlasQuery, BloomAtlasDataSourceOptions>) {
  const change = <K extends keyof BloomAtlasQuery>(key: K, value: BloomAtlasQuery[K]) => {
    onChange({ ...query, [key]: value });
    onRunQuery();
  };
  return (
    <>
      <InlineField label="Dataset">
        <Select
          value={query.queryType ?? 'observations'}
          options={choices}
          onChange={(choice) => change('queryType', choice.value as QueryType)}
        />
      </InlineField>
      {(query.queryType ?? 'observations') === 'observations' && (
        <>
          <InlineField label="Continent">
            <Input value={query.continent ?? ''} onChange={(event) => change('continent', event.currentTarget.value)} />
          </InlineField>
          <InlineField label="Country code">
            <Input value={query.country ?? ''} onChange={(event) => change('country', event.currentTarget.value)} />
          </InlineField>
          <InlineField label="Biome">
            <Input value={query.biome ?? ''} onChange={(event) => change('biome', event.currentTarget.value)} />
          </InlineField>
          <InlineField label="Month">
            <Input value={query.month ?? ''} onChange={(event) => change('month', event.currentTarget.value)} />
          </InlineField>
          <InlineField label="Species ID">
            <Input value={query.speciesId ?? ''} onChange={(event) => change('speciesId', event.currentTarget.value)} />
          </InlineField>
        </>
      )}
      {((query.queryType ?? 'observations') === 'observations' || query.queryType === 'species') && (
        <InlineField label="Limit (1–200)">
          <Input
            type="number"
            value={query.limit ?? 200}
            onChange={(event) => change('limit', Number(event.currentTarget.value))}
          />
        </InlineField>
      )}
    </>
  );
}
