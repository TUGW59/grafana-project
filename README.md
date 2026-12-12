# BloomAtlas · Hidden Flora of the World

SEN0415 Advanced Web Programming · Final Project (Grafana plugins)

**Group:** BloomAtlas

| Member | Student number | Plugin |
|---|---|---|
| Samira Porduğan | 2300006029 | Flower Story |
| Tuğçe Topuz | 2200004231 | World Explorer |

BloomAtlas is a global flower atlas inside Grafana. You explore real flower observations with source and licence information on a world map, pick one, and open its story: photo and credit, name origin, regional flowering season, habitat and similar flowers.

---

## Plugins

| Plugin | ID | Shows | What it does |
|---|---|---|---|
| World Explorer | `tugcetopuz-bloomatlasworld-panel` | `Developed by Tuğçe Topuz` | World map of iNaturalist observations, filters (continent, biome, month, species), zoom and pan, observation insights, comparison of two observations, WebSocket replay, link to Flower Story |
| Flower Story | `samirapordugan-bloomatlasstory-panel` | `Developed by Samira Porduğan` | Story page for one species: observation photo with credit, reference gallery, name origin, regional flowering evidence, habitat (Kew POWO), Bloom Oracle similar flowers, link back to World Explorer with the filters kept |

Both are custom Grafana panel plugins written in TypeScript and React. The main content of every dashboard comes from these two panels.

---

## Architecture

```mermaid
flowchart LR
  A[iNaturalist, Kew POWO, Wikimedia Commons, RESOLVE] --> B[scripts/etl]
  B --> C[data snapshot JSON]
  C --> D[Deno REST API]
  D -->|HTTP| E[Infinity or BloomAtlas Data]
  E --> F[World Explorer panel]
  E --> G[Flower Story panel]
  D -->|Historical Replay and opt-in Live| F
  F -->|flowerId, observationId| G
```

- `scripts/etl/`: Python scripts that collect and check the data (licenses, research grade, open location).
- `packages/contracts/`: shared data types and validation used by the API.
- `api/`: Deno REST API (`/v1/species`, `/v1/observations`, `/v1/filters`, `/v1/stories`, `/v1/gallery`) and the WebSocket endpoints `/v1/replay` and `/v1/live`.
- `plugins/`: World Explorer, Flower Story and BloomAtlas Data.

---

## Quick start

Requirements: Docker Desktop (on Windows with WSL 2) and an internet connection for the first run.

Clone the project and validate your local candidate package before starting.
The package stays outside the repository.

```bash
cd /absolute/path/to/grafana-project
# A separately provisioned, validated local candidate dataset is required.
export BLOOMATLAS_DATASET_DIR=/absolute/private/dataset-directory
deno run --allow-read="$BLOOMATLAS_DATASET_DIR" api/src/preview.ts --dataset-dir "$BLOOMATLAS_DATASET_DIR" --check
export BLOOMATLAS_UID=$(id -u) BLOOMATLAS_GID=$(id -g)
read -rs -p "Local Grafana admin password: " BLOOMATLAS_ADMIN_PASSWORD; echo
export BLOOMATLAS_ADMIN_PASSWORD
docker compose up
```

The private candidate collections are intentionally absent from the public repository. See [dataset package](docs/dataset-package.md). The accepted local baseline has 30 species and 449 observations; a later private candidate has 38 species and 538 observations. Both require separate rights review before distribution. Do not run this alongside another instance using the same ports.

The first run builds both panels and the BloomAtlas datasource and downloads Grafana.

The root Compose profile copies the public provisioning and dashboard files into isolated readable volumes before Grafana starts. When modifying those public files later, recreate only the target project's provisioning service (`docker compose up -d --force-recreate provisioning`) and restart its Grafana service. Never remove volumes to fix permissions.

- World Explorer: http://localhost:3400/d/bloomatlas-world-preview
- Flower Story: http://localhost:3400/d/bloomatlas-story-preview

The default dashboards use BloomAtlas Data and retrieve all matching
observations from the candidate package. Sign in as `admin` for dashboard
queries and for **Save & test** in Connections → Data sources → BloomAtlas Data.
Infinity remains available in Explore. Set `BLOOMATLAS_DASHBOARD_DATASOURCE=infinity`
to provision dashboards with Infinity's bounded World view. Anonymous Grafana
access is off by default.

Stop with `Ctrl+C`, then `docker compose down` (while the environment variables remain set). Unset the local password afterwards.

Ports 3400 (Grafana) and 18183 (API) must be free by default. For an isolated instance, set different `BLOOMATLAS_GRAFANA_PORT` and `BLOOMATLAS_API_PORT` values and use a separate Compose project name. Provisioning supplies the API port to the local Replay and Live panels. See [runtime validation](docs/runtime-validation.md).

Set `BLOOMATLAS_LIVE=1` before startup to enable opt-in iNaturalist activity.
The local API polls eligible observations for the catalogue’s iNaturalist taxa
once per minute, backs off on failure and sends counts and timestamps to World
Explorer over WebSocket. Historical Replay continues to use the selected
snapshot records. The live feed is independent of the World Explorer filters.

## How to use

1. Open World Explorer. Filter by continent, biome, month or species.
2. Hover or click an observation on the map to see its details. Use the map buttons to zoom and pan.
3. Press **Play** in the replay box to stream the recorded observations one by one.
4. Open **Flower Story** for the selected observation.
5. In Flower Story, switch between reference photos, read the name origin and regional flowering notes, and open **Why this result?** under Bloom Oracle.
6. Use **Back to World Explorer** to return with your filters kept.

---

## Data sources and licenses

| Data | Source | License and credit |
|---|---|---|
| Observations and observation photos | [iNaturalist](https://www.inaturalist.org) | Only CC0 and CC BY observations and photos, research grade, open location. Every photo shows its owner and license and links to the original observation. |
| Botanical profiles (family, growth form, climate, native range) | [Kew Plants of the World Online](https://powo.science.kew.org) | Linked per species |
| Reference photos | [Wikimedia Commons](https://commons.wikimedia.org) | Only CC BY and CC BY-SA. Author, license and original file are linked under each photo. |
| Name origins | Sources found through [Wikidata](https://www.wikidata.org) | Publisher and access date shown under each text |
| Regional flowering and cultural notes | Per species, for example [Woodland Trust](https://www.woodlandtrust.org.uk) | Source link shown under each note |
| Biomes and ecoregions | [RESOLVE Ecoregions 2017](https://ecoregions.appspot.com) | CC BY 4.0 |

Notes:

- Observation dates are not used as flowering evidence.
- Traditional uses are shown as they were recorded in the sources. Nothing in BloomAtlas is medical advice.

---

## Bonus Claims

| Bonus | What we did | Where |
|---|---|---|
| Datasource usage | Infinity datasource reads our Deno API | `provisioning/datasources/infinity.yaml` |
| Datasource operations | Dashboard variables send continent, biome, month and species as query parameters; the API filters on the server | `api/src/app.ts`, `dashboards/world-explorer.json` |
| Panel operations | World: filters, hover, click, zoom, pan, focus, insights, comparison, panel options. Story: panel options (show sources, mock mode), responsive layout, gallery switching, links between the two panels | `plugins/*/src/components/` |
| AI | Bloom Oracle: weighted nearest-neighbor similarity over family, growth form, climate and native regions, with an explanation for every result and a benchmark against a simple baseline | `plugins/samirapordugan-bloomatlasstory-panel/src/utils/bloomOracle.ts`, `oracleBenchmark.ts`, `docs/ai-evaluation.md` |
| WebSocket | **Historical Replay** streams recorded observations directly from the Deno API to World Explorer. The instructor confirmed this is sufficient for the WebSocket bonus. The opt-in iNaturalist Live feed is additional evidence for the same criterion. Count the bonus once. | `api/src/replay.ts`, `api/src/live.ts`, World Explorer |
| Custom Data Source | BloomAtlas Data supplies typed Grafana queries over the signed-in proxy. This is a separate bonus. A Data Source hop is optional for WebSocket eligibility. | `plugins/tugcetopuz-bloomatlasdata-datasource` |
| Superset custom chart | A separate local 4.1.2 stack registers the BloomAtlas Seasonal Observation Atlas with Tuğçe's name, continent × observation-month counts, filters, tooltips and a colour scale. The staging chart rendered 538 observations and filtered Vitex to 4; chart ID 2 reopened and private dashboard ID 2 rendered. Observation month is not flowering evidence. | [Superset setup and acceptance](superset/README.md), `superset/seasonal-atlas/` |
| Tests | GitHub Actions checks both panels, BloomAtlas Data, the Deno API, shared contracts, ETL and Compose configuration. | `.github/workflows/ci.yml` |
| GitHub | Public repository with pull requests | https://github.com/TUGW59/grafana-project |
| Documentation | This README | `README.md` |
| Good code | TypeScript types, separate adapters, components and utils, shared contracts, lint and typecheck in CI | whole repository |
| YouTube | Demo publication pending approval | [Demo and delivery checklist](docs/demo-and-delivery.md) |

**Local 538 staging acceptance (6 December 2026):** The private 38-species/538-observation candidate rendered in isolated Grafana at `127.0.0.1:3608`; Türkiye selected 55 observations across 11 species. Superset dataset `seasonal_observations_538_staging` has 322 groups totaling 538. The final private 38/538 editorial revision retains the identical observation snapshot, four earlier gallery replacements, seven earlier name-origin corrections, and adds 13 sourced name-origin revisions plus two clarified gallery credits. Its rights review remains PENDING. The existing 449-observation table remains intact. These results do not grant publication rights; see [final report](docs/final-report.md).

---

## Running the tests

```bash
cd plugins/samirapordugan-bloomatlasstory-panel && npm ci && npm run test:ci
cd ../tugcetopuz-bloomatlasworld-panel && npm ci && npm run test:ci
cd ../../api && deno task test
cd .. && deno test --allow-read packages/contracts/tests/
python3 -m unittest discover -s scripts/etl -p "test_*.py"
```

---

## Screenshots

---

## Known limitations

- Historical Replay uses recorded observations. The optional iNaturalist Live feed reports current provider activity.
- The data set is a small, hand-checked selection of species, not all flowers in the world.
- Bloom Oracle compares the botanical features we have; it is not species identification.
