# BloomAtlas custom datasource

This frontend datasource uses a signed-in Grafana plugin proxy route to
`http://api:8000`. The Compose option `BLOOMATLAS_DASHBOARD_DATASOURCE=custom`
selects it for World Explorer and Flower Story at provisioning time.

It supports typed `observations`, `species`, `options`, `stories`, and
`gallery` frames, preserving query `refId` and null values.

The datasource is frontend-only: browser queries use the instance-provided
Grafana proxy URL plus `/bloomatlas`; `/api/ds/query` is not a test of its
frontend `query()` function. In a signed-in browser, use Save & Test and inspect
A/B/C (World) and A/B/C/D/E (Story). Compare with Infinity against the same
read-only candidate snapshot.
