import { buildQueryContext, QueryFormData } from '@superset-ui/core';

export default function buildQuery(formData: QueryFormData) {
  return buildQueryContext(formData, base => [
    {
      ...base,
      columns: ['continent', 'observation_month', 'snapshot_version'],
      metrics: [
        {
          expressionType: 'SQL',
          sqlExpression: 'SUM(observation_count)',
          label: 'observations',
        },
      ],
      is_timeseries: false,
      row_limit: 1000,
    },
  ]);
}
