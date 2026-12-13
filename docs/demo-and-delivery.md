# Demo and final delivery checklist

## Final release (13 December 2026)

The bundled, approved dataset contains 38 species, 536 observations, 38 name-origin records and 76 gallery records. See [data release record](data-release.md) for the approval and hash. Earlier 449- and 538-observation staging packages are historical, not the submitted dataset.

## Run from the extracted ZIP

Requirements: Docker Compose with a running Docker engine, internet for the first build, and Ubuntu/WSL2 with Python 3 for the optional Superset stack.

- Grafana: run `docker compose up` from the project root. Open [World Explorer](http://localhost:3400/d/bloomatlas-world-preview) and [Flower Story](http://localhost:3400/d/bloomatlas-story-preview).
- Superset: from the project root run `bash start-superset.sh`. Follow its printed chart URL and local password-file command. It builds the custom frontend and seeds the bundled release automatically. See [Superset setup](../superset/README.md) for alternative port and stop commands.
- No private staging dataset, old Docker volume or external frontend checkout is required. Do not include private credentials in the submission.

## Demo script

1. Introduce the two Grafana panels and their developers, the 536 observations and 38 species.
2. World Explorer: demonstrate filters, map selection, zoom, Trail, Insights and Compare.
3. Replay: demonstrate Play, Pause, Resume and Reset. Explain that it streams historical observations via WebSocket, not live field observations.
4. Flower Story: show photo attribution, gallery, sourced name origin, regional flowering, Bloom Oracle explanation and return navigation.
5. Demonstrate BloomAtlas Data with Save & test. If available, explain the optional live feed as additional evidence for the same WebSocket bonus.
6. Superset: open the saved Seasonal Observation Atlas, show 536 recorded observations and developer attribution. Demonstrate species/family filters, tooltips and percentage display if verified during the demo. Observation month is not flowering evidence.

Do not expose local passwords, private staging paths or authorization headers in a recording.

## Delivery checks

| Check | Evidence |
|---|---|
| Final data release | [Release record](data-release.md), 536 observations; two non-redistributable observations removed |
| Grafana clean installation | Recorded in the release record; both dashboards and datasource validated |
| Superset clean installation | [CI job](https://github.com/TUGW59/grafana-project/actions/runs/49104869308/job/151051062348): 536 observations, 322 groups, source hash, saved chart, Chromium rendering and repeated startup passed |
| Superset interactive filters | Earlier private staging tests; final smoke verifies chart rendering but not every interactive control |
| WebSocket | Historical Replay qualifies per instructor; count Replay and optional Live once |
| Source ZIP | Archive the final main commit, including data/release, both panels, datasource, API, Superset source and setup files |
| Demo video and CATS upload | Verify playable video and successful submission separately; not asserted by CI |

Repository: https://github.com/TUGW59/grafana-project
