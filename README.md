# BloomAtlas · Hidden Flora of the World

**SEN0415 Advanced Web Programming | Final Project | Fall 2026–2027**

BloomAtlas is a source-linked flora exploration platform developed for the Grafana / Superset final project track. The project combines **two independent Grafana panel plugins**, **one custom Grafana datasource**, **a Deno REST API with WebSocket support**, and **an independent Apache Superset custom chart** built on the same validated release dataset.

**Final submitted release:** **38 species · 536 real observations · 38 name-origin records · 76 gallery records**

**Demo video:** https://youtu.be/bzDHOick288

[Quick start](#quick-start) · [Project structure](#project-structure) · [Feature evidence](#feature-evidence-with-screenshots) · [Architecture](#architecture) · [Data and licensing](#data-and-licensing) · [Bonus evidence](#bonus-evidence) · [Tests and verification](#tests-and-verification)

---

## Team

| Developer | Student number | Main responsibility |
|---|---:|---|
| **Tuğçe Topuz** | 2200004231 | World Explorer panel, BloomAtlas Data datasource, Superset Seasonal Observation Atlas |
| **Samira Porduğan** | 2300006029 | Flower Story panel, Bloom Oracle |

Important implementation note: **the two panel plugins remain separate plugins**. They share the API, the release dataset and provisioning infrastructure, but their codebases and responsibilities are distinct.

Repository: [TUGW59/grafana-project](https://github.com/TUGW59/grafana-project)

---

## Quick start

### Requirements

- Docker Desktop with WSL2 on Windows, or Docker Engine with Docker Compose on Linux.
- Internet access on the first run to pull Docker images and install build-time dependencies.
- Free local ports:
  - **3400** → Grafana
  - **18183** → BloomAtlas API
  - **8088** → optional Superset demo
- For the optional Superset stack: Ubuntu/WSL2, Bash and Python 3.

### 1) Open the project root

For the CATS ZIP, extract the archive and open a terminal **inside the `BloomAtlas/` root**, where these files exist:

- `docker-compose.yaml`
- `README.md`
- `start-superset.sh`

Or clone from GitHub:

```bash
git clone https://github.com/TUGW59/grafana-project.git
cd grafana-project
```

### 2) Run Grafana and the API

```bash
docker compose up -d
```

This starts:

- Grafana
- Deno API
- plugin build/provisioning steps
- both dashboards
- bundled final release dataset

### 3) Open the dashboards

| Component | URL |
|---|---|
| World Explorer | http://localhost:3400/d/bloomatlas-world-preview |
| Flower Story | http://localhost:3400/d/bloomatlas-story-preview |
| Grafana health | http://localhost:3400/api/health |
| API health | http://localhost:18183/health |

Local default Grafana credentials for editing / datasource testing:

- **Username:** `admin`
- **Password:** `admin`

### Useful commands

```bash
docker compose ps
docker compose logs --tail=80 grafana api
docker compose stop
```

Restart later with:

```bash
docker compose up -d
```

### 4) Run Superset (optional bonus stack)

From the same project root:

```bash
bash start-superset.sh
```

This script:

- validates the final bundled release,
- creates the Superset aggregate CSV,
- builds the custom chart image,
- initializes PostgreSQL,
- provisions the saved chart,
- verifies the final observation count and source SHA-256.

Default address:

- **Superset:** http://127.0.0.1:8088

The script prints:

- the exact chart URL,
- the generated local admin password path,
- verification output.

If needed:

```bash
bash start-superset.sh status
bash start-superset.sh stop
```

If port 8088 is occupied:

```bash
BLOOMATLAS_SUPERSET_PORT=8089 bash start-superset.sh
```

> **First-start note:** on slower systems the first PostgreSQL health check may lag behind Compose startup. In that case, wait until the analytics container becomes healthy, then run `bash start-superset.sh` again. The cached build is reused.

---

## Project structure

BloomAtlas contains four main technical layers:

1. **Grafana user experience**
   - `tugcetopuz-bloomatlasworld-panel` → World Explorer
   - `samirapordugan-bloomatlasstory-panel` → Flower Story

2. **Custom Grafana datasource**
   - `tugcetopuz-bloomatlasdata-datasource`
   - reads BloomAtlas API endpoints and returns typed frames

3. **Backend and data delivery**
   - Deno REST API
   - WebSocket-based Historical Replay
   - bundled validated release files in `data/release/`

4. **Independent analytics bonus**
   - Apache Superset 4.1.2 custom chart
   - PostgreSQL-backed aggregate analytics

---

## Feature evidence with screenshots

This section is intentionally detailed because **each screenshot demonstrates a different feature or grading-relevant capability**.

Also note the visible authorship markers in the interfaces:

- **World Explorer** views visibly state **“Developed by Tuğçe Topuz”**.
- **Flower Story** includes **“Developed by Samira Porduğan”** in the lower section.
- **Superset Seasonal Observation Atlas** includes **“Developed by Tuğçe Topuz”** on the chart itself.

The credits are visible in the relevant header, footer and chart captures; not every viewport includes the footer.

### Grafana — two provisioned dashboards

The BloomAtlas folder contains separate Flower Story and World Explorer dashboard entries. The screenshot documents provisioning of both dashboard views; it is not itself evidence of plugin package registration.

![Grafana BloomAtlas folder — Flower Story and World Explorer dashboards](docs/screenshots/grafana-dashboard-list.png)

### A. World Explorer — Tuğçe Topuz

Plugin ID: `tugcetopuz-bloomatlasworld-panel`

World Explorer is the main exploratory interface of the project. It supports map-based browsing, filtering, replay, detailed specimen inspection, cross-dashboard navigation, insights and comparison views.

#### A1. Main dashboard overview

Shows:
- project branding,
- filter bar,
- dataset / source / license button,
- replay area,
- tab navigation,
- visible authorship (“Developed by Tuğçe Topuz”).

![World Explorer overview](docs/screenshots/world-explorer-overview.png)

#### A2. Explore tab with map and observation trail

Shows:
- clustered world map,
- marker counts,
- observation trail on the right,
- pagination in the observation list,
- interaction between map selection and trail results.

![World Explorer map and observation trail](docs/screenshots/world-explorer-map-trail.png)

#### A3. Insights tab

Shows:
- summary metrics,
- matching record counts,
- species count,
- known geography coverage,
- known biome coverage,
- month-based distribution,
- continent distribution,
- visible footer attribution.

The screenshot demonstrates the panel-level analysis view alongside the map interface.

![World Explorer insights](docs/screenshots/world-explorer-insights.png)

#### A4. Compare tab

Shows:
- side-by-side comparison of two observations,
- family, country, continent, biome, ecoregion,
- observer and license information,
- source links for both compared observations.

This is one of the custom comparison operations expected from the panel work.

![World Explorer compare](docs/screenshots/world-explorer-compare.png)

#### A5. Country Coverage tab

Shows:
- country-level observation totals,
- species totals by country,
- explicit denominator note,
- unresolved / unknown country counts,
- tabular coverage summary.

This demonstrates a separate information mode beyond map exploration.

![World Explorer country coverage](docs/screenshots/world-explorer-country-coverage.png)

#### A6. Specimen Stage and Flower Story transition

Shows:
- selected specimen details,
- observation metadata,
- source links,
- **“Explore Flower Story”** CTA,
- cross-dashboard navigation bridge from World Explorer to Flower Story,
- similar observation matching section.

This is important because it demonstrates the navigation control connecting the two independent panel plugins.

![World Explorer story transition CTA](docs/screenshots/world-explorer-story-cta.png)

#### A7. Türkiye filtering

Shows:
- the project filtered to **Türkiye (TR)**,
- **55 observations / 11 species**,
- observation trail restricted to Türkiye,
- replay count adapted to the filtered result set.

This is useful because the Türkiye scenario was explicitly checked during local release verification.

![World Explorer filtered to Türkiye](docs/screenshots/world-explorer-turkiye-filter.png)

#### A8. Türkiye zoomed cluster interaction

Shows:
- zoomed map state over Türkiye,
- cluster counts at local scale,
- map control buttons,
- synchronized trail list,
- active selection behavior.

The 8× zoomed state demonstrates detailed regional inspection.

![World Explorer Türkiye zoom interaction](docs/screenshots/world-explorer-turkiye-zoom.png)

#### A9. Historical Replay — pause and resume

Historical Replay streams previously recorded observations over WebSocket, not new field sightings. The first capture shows the paused state at **9/200**, with Resume available. The second shows **Connected · historical replay** and the counter at **12/200**, demonstrating resumed playback and progress. Both retain the World Explorer developer credit in the header.

![Historical Replay paused at 9 of 200 observations](docs/screenshots/websocket-replay-paused.png)

![Historical Replay connected and progressed to 12 of 200 observations](docs/screenshots/websocket-replay-connected.png)

#### A10. World Explorer feature summary

World Explorer includes all of the following:

- interactive world map,
- clustering,
- filtering by continent / country / biome / month / species,
- historical replay,
- observation trail,
- specimen stage,
- compare view,
- insights view,
- country coverage view,
- observation matching,
- navigation into Flower Story.

---

### B. Flower Story — Samira Porduğan

Plugin ID: `samirapordugan-bloomatlasstory-panel`

Flower Story focuses on a selected flower and combines observation evidence, reference gallery, name origin, flowering evidence, habitat information, cultural notes and the explainable Bloom Oracle recommendation area.

#### B1. Flower Story overview — first gallery photo

Shows:
- selected flower (`lotus-nucifera` / Sacred Lotus),
- first gallery photo,
- family and observation metadata,
- back-navigation to World Explorer,
- story section start,
- per-image credit / license / provenance details.

![Flower Story overview photo 1](docs/screenshots/flower-story-overview-photo1.png)

#### B2. Flower Story overview — second gallery photo

Shows:
- gallery switching using **Photo 1 / Photo 2**,
- second reference image,
- persistent story context.

Together with the first photo, this capture demonstrates **multi-image gallery browsing**.

![Flower Story overview photo 2](docs/screenshots/flower-story-overview-photo2.png)

#### B3. Regional flowering and observation evidence

Shows:
- regional flowering evidence by month,
- linked regional reference,
- observation evidence block,
- observation photo and metadata.

This screenshot is important because it demonstrates that the project distinguishes between:

- **regional flowering evidence from literature**, and
- **observation evidence from the dataset**.

![Flower Story regional flowering evidence](docs/screenshots/flower-story-regional-evidence.png)

#### B4. Habitat, cultivation, cultural story and Bloom Oracle

Shows:
- habitat & range,
- cultivation,
- traditional use & safety,
- cultural story,
- **Bloom Oracle · Similar Flowers**,
- explanation blocks for “Why this result?”.

This is one of the strongest screenshots because it shows the **AI / similarity / explainability** bonus evidence directly inside the dashboard.

It also visibly shows the footer credit **“Developed by Samira Porduğan”**.

![Flower Story Bloom Oracle and explainability](docs/screenshots/flower-story-bloom-oracle.png)

#### B5. Flower Story feature summary

Flower Story includes:

- linked navigation from World Explorer,
- gallery image switching,
- citation-rich story content,
- name origin explanation,
- regional flowering evidence,
- observation evidence,
- habitat / cultivation / traditional-use sections,
- explainable Bloom Oracle results,
- back-navigation to World Explorer.

---

### C. BloomAtlas Data — custom Grafana datasource

Plugin ID: `tugcetopuz-bloomatlasdata-datasource`

The project includes a custom Grafana datasource rather than relying only on static JSON panels. It reads the BloomAtlas Deno API and powers both dashboards.

The local Grafana **Save & test** action returned the green success message **“BloomAtlas API health response received”**. The fixed internal route notice confirms that the plugin uses its configured proxy route rather than a user-supplied URL or token. This is direct evidence of a successful API health check from the custom datasource, not a test of every datasource query. The datasource supplies typed query results for the two panels; their screenshots provide complementary evidence of populated data.

![BloomAtlas Data — successful Save & test: BloomAtlas API health response received](docs/screenshots/bloomatlas-data.png)

---

### D. Superset Seasonal Observation Atlas — Tuğçe Topuz

This is a separate bonus implementation outside the Grafana panels.

It is implemented in `superset/seasonal-atlas/` and displayed through Apache Superset 4.1.2.

#### D1. Registered PostgreSQL dataset

The **Datasets** page lists `public.seasonal_observations`, a physical dataset connected to the **BloomAtlas analytics** PostgreSQL database. The startup script registers this dataset automatically from the bundled release. The single row in this management list represents one registered dataset, not one observation.

![Superset — registered seasonal_observations dataset](docs/screenshots/superset-dataset.png)

#### D2. Saved custom chart

The **Charts** page lists **BloomAtlas Seasonal Observation Atlas**, backed by `public.seasonal_observations`. Open this saved chart, or use the exact Explore URL printed by `bash start-superset.sh`. The final installation automatically provisions the chart; a separate Superset dashboard is not automatically created or required to open it.

![Superset — saved Seasonal Observation Atlas custom chart](docs/screenshots/superset-saved-chart.png)

#### D3. Seasonal Observation Atlas visualization

The rendered custom chart displays the **536 recorded observations** by continent and observation month, a colour scale, an explicit Unknown category and the developer credit **“Developed by Tuğçe Topuz”** in its footer. The SQL export contains 322 aggregate groups before the Explore query combines them into continent/month groups. The Explore row count is not the number of individual observations.

![Superset Seasonal Observation Atlas — 536 recorded observations and developer attribution](docs/screenshots/superset-seasonal-observation-atlas.png)

The chart supports species/family filtering, cell tooltips and a percentage-display option. The final clean-install smoke test verified rendering, count, attribution and repeated startup; it did not separately exercise every interactive control.

#### D4. Optional SQL verification

In **SQL → SQL Lab**, select the **BloomAtlas analytics** database and run this read-only query if SQL Lab access is enabled. It provides a direct check of the stored aggregate and the observation total:

```sql
SELECT COUNT(*) AS aggregate_groups,
       SUM(observation_count) AS total_observations
FROM public.seasonal_observations;
```

The local SQL Lab execution on 13 December 2026 returned **322 aggregate groups and 536 observations**, matching the bundled release and CI verification. The query sums `observation_count`; counting SQL rows alone would not count the original observations.

![SQL Lab — successful query returning 322 aggregate groups and 536 observations](docs/screenshots/superset-sql-verification.png)

#### D5. Interactive species filtering — verified locally

In Explore, add the `species` column to Filters, choose the `IN` operator, select `Rosa canina` and click **Update chart**. The local final installation shows **25 recorded observations** instead of the unfiltered 536. The result contains 10 continent/month query rows, rather than 74 in the unfiltered chart. The heatmap and colour scale are recomputed for the selected species (0–5 observations per cell). The screenshot preserves the active filter, observation count and **“Developed by Tuğçe Topuz”** attribution. This is evidence of a working filter, not merely a visible filter control.

![Superset species filter — Rosa canina, 25 recorded observations](docs/screenshots/superset-filtered-atlas.png)

Remove the filter and click **Update chart** to return to the full dataset. Do not save temporary demonstration filters over the default chart.

#### D6. Percentage display (optional demonstration)

In Customize → Display, enable **Share within continent** to show each month's share of the corresponding continent's total. This option is implemented, but its final runtime behaviour has not been verified by the supplied screenshots. Turn it off again to restore the default count view.

Observation month is not flowering evidence. See [Superset setup and acceptance](superset/README.md) for the reproducible installation and test record.

---

## Architecture

```mermaid
flowchart LR
  A[iNaturalist / Kew / Commons / RESOLVE] --> B[Python ETL and validation]
  B --> C[Bundled release dataset + manifest]
  C --> D[Deno REST API]
  D --> E[Custom Grafana datasource]
  E --> F[World Explorer]
  E --> G[Flower Story]
  D -->|WebSocket replay| F
  F <-->|selected flower + observation context| G
  C --> H[Aggregate CSV export]
  H --> I[PostgreSQL]
  I --> J[Superset custom chart]
```

| Layer | Technology |
|---|---|
| Frontend dashboards | Grafana 13.2.4, React, TypeScript |
| Panel plugins | World Explorer, Flower Story |
| Datasource | BloomAtlas Data custom datasource |
| API | Deno 2.9.8 |
| Streaming | WebSocket Historical Replay |
| Validation / ETL | Python scripts |
| Analytics bonus | Apache Superset 4.1.2 + PostgreSQL 16 |
| Delivery | Docker Compose + GitHub Actions |

---

## Data and licensing

The submitted release is bundled under `data/release/`.

| File | Description |
|---|---|
| `manifest.json` | release metadata and SHA-256 hashes |
| `bloomatlas.json` | 38 species and 536 final observations |
| `name-origins.json` | 38 name-origin records |
| `gallery.json` | 76 gallery records |

### Final release note

An earlier candidate contained **538** observations. During release auditing, **2 observations were removed** because their iNaturalist licenses had changed after collection.

Removed observation IDs:

- `inat-411886664`
- `inat-418190262`

Therefore, the **final submitted release is 536 observations**.

### Sources used

| Source | Purpose |
|---|---|
| iNaturalist | research-grade observations, open location, photo reference and attribution |
| Kew Plants of the World Online | taxonomy, distribution and botanical context |
| Wikimedia Commons | gallery reference photos |
| Wikidata and linked sources | name-origin research |
| regional botanical references | regional flowering evidence and cultural notes |
| RESOLVE Ecoregions 2017 | biome and ecoregion support |

### Licensing note

The release contains attribution metadata and source links. The approval for the bundled 536-observation package is recorded in [docs/data-release.md](docs/data-release.md). Internal candidate-version strings and source-specific review notes can still appear in the interface; they do not replace the documented release decision. It does **not** bundle all remote images as offline binary copies. Some remote photos may fail if the upstream source becomes unavailable.

Observation month is used as **recorded observation date**, not as proof of flowering season.

Traditional-use notes are documentary content, **not medical advice**.

---

## Bonus evidence

| Bonus / rubric area | Evidence |
|---|---|
| Existing datasource usage | Infinity provisioned as alternative datasource |
| Datasource operations | custom datasource + API-backed query logic |
| Panel operations | filters, insights, compare, country coverage, gallery switching, navigation |
| Custom datasource | `tugcetopuz-bloomatlasdata-datasource` |
| AI / explainable retrieval | Bloom Oracle: weighted k-nearest-neighbor search over botanical profiles, with a per-feature explanation for each match; method, benchmark and baselines in [docs/ai-evaluation.md](docs/ai-evaluation.md) |
| WebSocket | Historical Replay in World Explorer |
| Additional analytics track | Superset Seasonal Observation Atlas |
| Git / CI / delivery | PRs, workflows, reproducible ZIP structure |
| Tests | Unit tests for all three plugins, the API, the shared contracts and the ETL scripts, run in CI |
| Documentation | This README with setup steps and feature screenshots |
| YouTube demo | [youtu.be/bzDHOick288](https://youtu.be/bzDHOick288) |

---

## Tests and verification

The final project was validated through both **CI** and **local manual verification**.

### Verified outcomes

| Check | Result |
|---|---|
| Grafana dashboards | both dashboards opened successfully |
| Final dataset | 38 species / 536 observations |
| Türkiye filter check | 55 observations / 11 species |
| BloomAtlas datasource | Save & test successful |
| Historical Replay | functioning in World Explorer |
| Flower Story navigation | functioning from World Explorer |
| Bloom Oracle | displayed with explainability blocks |
| Superset | custom chart rendered 536 observations; SQL Lab returned 322 aggregate groups |
| Superset species filter | `Rosa canina`: 25 recorded observations; local screenshot confirms the filtered heatmap |
| Superset percentage display | Implemented; no final runtime screenshot supplied |
| Unit tests | World Explorer 49, Flower Story 49, BloomAtlas Data 25, ETL 57, plus API and contract tests |

### CI evidence

The final runtime and delivery documentation at commit `66adb6c` passed **7/7 jobs** across the relevant workflows. This screenshot documentation update does not alter runtime code; the 7/7 result refers to the verified runtime baseline.

Relevant references:

- [Final documentation PR #36](https://github.com/TUGW59/grafana-project/pull/36)
- [Superset implementation PR #35](https://github.com/TUGW59/grafana-project/pull/35)
- [Superset clean-install run](https://github.com/TUGW59/grafana-project/actions/runs/49104869308/job/151051062348)
- [Data release note](docs/data-release.md)

---

## Suggested live demonstration order

1. Open **World Explorer**.
2. Show the main filter bar and dataset / source button.
3. Demonstrate the **Explore** tab.
4. Demonstrate **Insights**.
5. Demonstrate **Compare**.
6. Demonstrate **Country Coverage**.
7. Filter to **Türkiye** and show the localized result.
8. Show **Historical Replay**.
9. Open **Flower Story** from the selected observation.
10. Show gallery switching, name-origin content and flowering evidence.
11. Show **Bloom Oracle** and explain “Why this result?”.
12. Return to World Explorer.
13. Show **BloomAtlas Data → Save & test**.
14. Open **Superset Seasonal Observation Atlas** and demonstrate the 536-observation count, the SQL verification and the `Rosa canina` filter (25 observations).

---

## Repository layout

```text
BloomAtlas/
├── api/                    Deno API and WebSocket logic
├── dashboards/             provisioned Grafana dashboards
├── data/release/           approved final dataset
├── docs/                   screenshots and documentation
├── packages/contracts/     shared data contracts
├── plugins/                panel plugins and datasource plugin
├── provisioning/           Grafana provisioning files
├── scripts/                ETL and validation scripts
├── superset/               Superset custom chart implementation
├── docker-compose.yaml     Grafana + API stack
├── start-superset.sh       Superset helper script
└── README.md               this document
```

---

## Known limitations

- The project uses a **curated educational dataset**, not a full global flora database.
- External image hosting is outside project control.
- Historical Replay replays recorded events; it is not a proof of real-time field monitoring.
- Observation dates do not automatically prove flowering dates.
- Bloom Oracle and Observation Match are **similarity tools**, not species-identification systems.
- The first Superset build is resource-intensive and may take time on slower systems.
- The eight newest Türkiye species have name origins and photos but no botanical profile yet, so some Story sections show "No verified record available." and Bloom Oracle has no matches for them.

---

## Final note

BloomAtlas was prepared as a reproducible final project delivery package with:

- two independent Grafana panel plugins,
- one custom datasource,
- one Deno API,
- WebSocket functionality,
- a validated final release dataset,
- and an additional independent Superset visualization stack.

The screenshot set in this README was chosen deliberately so that **each image proves a different implemented feature**, and the visible developer attributions remain part of the documentation evidence.
