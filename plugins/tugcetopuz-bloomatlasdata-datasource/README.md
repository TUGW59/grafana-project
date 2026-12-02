# BloomAtlas custom datasource — isolated lab

This is an optional frontend-only datasource prototype. It leaves the current
Infinity datasource and both production dashboard JSON files unchanged. The
plugin has a fixed Grafana plugin proxy route to `http://api:8000`; there is no
user-editable host, credential, or arbitrary path.

It supports typed `observations`, `species`, `options`, `stories`, and
`gallery` frames, preserving query `refId` and null values. It is not enabled in
the current Compose profile and must only be loaded in a separate lab Grafana
instance after its package build and Save & Test checks pass.

The datasource is frontend-only: browser queries use the instance-provided
Grafana proxy URL plus `/bloomatlas`; `/api/ds/query` is not a test of its
frontend `query()` function. Run the isolated 3600 lab, use Save & Test and
inspect A/B/C (World) and A/B/C/D/E (Story). Compare with the original Infinity
queries against the same read-only candidate snapshot. Historical Replay is
not part of this 3600 lab acceptance (stable port mapping is unchanged).
