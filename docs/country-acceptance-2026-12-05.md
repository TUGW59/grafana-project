# Country candidate acceptance — 2026-12-05

Local branch: `codex/bloomatlas-country-filter`. Isolated Grafana 13.2.4 on `127.0.0.1:3607`, Deno API on `127.0.0.1:18191`, private 480-observation package mounted read-only. Main Grafana 3605, Superset 8088, and their volumes were not changed. This was a local candidate only; no publication approval.

## PASS

- Browser visual inspection rendered the World Explorer Country selector and Country Coverage table. Coverage displayed **38 of 195** represented, **157** without tagged observations, and **21** unknown or unresolved; the Türkiye row displayed **27 observations / 3 species**.
- Selecting `Türkiye (27)` set `var-country=TR`, displayed **27 of 27** matching observations and **3 species**, and reduced the map to 27 observations. The Flower Story link carried `var-country=TR` and the selected observation ID.
- With a temporary dashboard copy configured with `apiPort=18191` and API `BLOOMATLAS_GRAFANA_PORT=3607`, Historical Replay opened a WebSocket: status `Connected · historical replay`, progress observed at **8 / 27**. The source dashboard was not changed for this test.

## HOLD

- PR #24 Story return helper still drops `var-country`; full World → Story → World country round trip needs Samira's review. The Story plugin was not edited.
- A fresh isolated Grafana database initially stalled. A previously verified local Grafana DB checkpoint restored normal HTTP 200. Plugin unsigned allowlist was scoped to the isolated container. This is a test setup issue, not a public deployment claim.
- Gallery/photo and content rights remain pending; metadata matches are not acceptance decisions.

No PR was pushed or merged. Temporary acceptance containers and network were removed after the test; private data and Docker volumes were retained.
