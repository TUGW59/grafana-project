# BloomAtlas release architecture (P8 candidate)

## Data path and trust boundaries

```mermaid
flowchart LR
  A[Reviewed private candidate JSON] --> B[Deno loader and shared contracts]
  B --> C[REST and replay WebSocket]
  C --> D[Infinity datasource]
  D --> E[World Explorer]
  D --> F[Flower Story]
  C --> E
```

The private package (manifest plus three collections) is supplied outside Git. `api/src/dataset.ts` verifies names, SHA-256, counts and schema; `api/src/preview.ts` rejects missing packages rather than switching silently to the fictional fixture. `packages/contracts/mod.ts` validates shared species and observation fields. The API's list endpoints have a maximum page size of 200; both dashboards currently query the full 33-record candidate. A larger dataset requires pagination changes in both dashboards and panels before release.

Grafana Infinity is provisioned from `provisioning/datasources/infinity.yaml`; dashboard targets in `dashboards/` request REST data and pass filter variables into the API. The panels consume Grafana DataFrames through adapters. Navigation keeps species and observation identifiers and filter context in URL variables. Story components contain additional source-linked static profiles and an explanatory Bloom Oracle; those claims have their own provenance and are not interchangeable with the API collection.

The replay route checks the browser Origin against two local Grafana origins (3400 and 3500 on localhost/127.0.0.1), an exact known observation selection, unique IDs, and offset. It emits one historical event every 400 ms. The browser client maps 3400 to API 18183 and 3500 to API 18184, validates message order, and closes the connection on pause, reset, unmount, view switch or changed filter state. Replay is not live collection or an independently authenticated public feed. Do not expose the loopback ports publicly.

## Deployment

The root `docker-compose.yaml` runs a one-shot provisioning copy before Grafana, two plugin builds in the `plugins` service, and Deno API healthcheck. The public YAML/JSON files are copied into dedicated volumes with readable modes, then mounted read-only in Grafana. The private dataset is mounted read-only in the API container; Grafana's volume is scoped to its Compose project. Recreate the provisioning service after changing public YAML/JSON; do not delete another project's volumes. `deploy/review` and `deploy/p1` are historical profiles and are not the release profile.

## Acceptance limits

Historical P7.4 logs establish 30 API tests, 36 World tests, WebSocket 3500 origin smoke, two dashboard/Infinity runtime queries; those logs predate the P8 changes. Fresh 33 ETL tests and syntax/manifest checks were run in the P8 workspace. Story panel sources were not edited. New full CI, clean WSL install and browser acceptance remain HOLD until local execution. License-version, visual and text-rights reviews remain publication HOLD.
