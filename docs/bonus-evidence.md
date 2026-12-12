# Bonus evidence matrix — candidate, not awarded points

The instructor confirmed that Historical Replay qualifies as WebSocket evidence when the README identifies the data as recorded. The socket can run directly from Deno to World Explorer. Count the WebSocket bonus once. Custom Data Source is assessed separately. The official CATS due date remains unconfirmed.

| Criterion | Code and actual behavior | Evidence and current status | Remaining proof |
|---|---|---|---|
| Existing datasource usage | Infinity provisioning and dashboard targets | Grafana queried the 449-row candidate, returned 200 World rows with the full total and fetched the exact Story observation | Approved demo capture |
| Datasource operations | `api/src/app.ts` applies continent, biome, month and species filters; the API carries totals and exact IDs | Expanded Grafana queries and pagination regression | Approved demo capture |
| Panel operations | World map, cluster/zoom, Trail/Stage, Insights/Compare, Replay and Story gallery/navigation | Browser checked filters, map navigation, Insights, Compare and Replay on the 449-row candidate. All 19 new Story routes and filtered returns passed. | Approved demo capture |
| Additional panel | Two custom panel plugins are included; rubric interpretation of “additional” is not confirmed | Source PASS; category eligibility HOLD | Current instructor rubric |
| WebSocket (one bonus) | `api/src/replay.ts` streams recorded observations directly to `ObservationReplay.tsx`. `api/src/live.ts` supplies optional live iNaturalist activity. | Replay controls and filter cleanup passed in Chromium. PR #18 also received a real update aggregate. | README identifies Replay as recorded. A new live event is optional for the bonus. |
| Bloom Oracle / AI | Story `bloomOracle.ts`, `oracleBenchmark.ts`, `docs/ai-evaluation.md`; weighted feature similarity | Expanded candidate has 30 profiles and 24 eligible genus benchmark queries | Story owner review for the six additional profiles |
| GitHub | `.github/workflows/ci.yml`; repo URL in README | PRs #16–#19 merged after CI and acceptance | Final Story integration review |
| Tests and docs | Both panels, datasource, Deno, Python ETL and Compose CI | Clean candidate installation and browser regression | Publish evidence after review |
| Custom datasource | `plugins/tugcetopuz-bloomatlasdata-datasource`; typed frontend queries over the signed-in Grafana proxy | PR #16 passed Save & Test and baseline browser DataFrame parity. Expanded World shows all 449 matching observations | Approved demo capture |
| Superset custom chart | `superset/seasonal-atlas/` registers BloomAtlas Seasonal Observation Atlas with Tuğçe's name, continent × observation-month counts, filters, tooltips and colour scale | Signed-in chart picker, Explore render, 538 total, Vitex filter to 4, chart ID 2 reopen, and draft dashboard ID 2 render PASS on staging dataset; final unfiltered chart ID 2 reopened at 538. The 449 baseline is preserved. | Approved demo capture and data rights decision. |
| Third panel / YouTube | Outside current delivery scope or awaiting publication | NOT TESTED | Instructor rubric and publication decision |

Identify Replay as historical and the candidate dataset as awaiting publication approval in the demo.

## Final coursework gate

| Required evidence | Current result | Open gate |
|---|---|---|
| Two independent Grafana panels and student names | World and Story builds and browser views PASS; Tuğçe and Samira names visible | Samira PR #24 owner review and final source integration acceptance |
| Reproducible source, README, Docker and tests | Local source-only final candidate, setup guide, CI workflow and targeted API/World checks PASS | Remote final branch/PR and CI require explicit approval |
| Real observations, credits and sources | Private 38/538 candidate, linked sources and attribution fields PASS technically | 1190 rights/content decisions PENDING; CATS/public scope separate |
| Custom Datasource and panel operations | Previous signed-in Save & Test PASS; current World uses BloomAtlas Data A–D DataFrames, map/Trail/Stage/Country/Match PASS | Final admin Save & Test on isolated candidate not repeated |
| AI, WebSocket and Superset bonuses | Explainable Observation Match, Oracle evaluation, historical Replay WebSocket, and Superset custom chart have recorded evidence | Samira Oracle profile review; no score guaranteed |
| Demo and submission | Script and capture steps prepared | Approved screenshots/video, public YouTube and CATS upload not done |

## Superset local candidate

**6 December 538 staging acceptance:** In the signed-in Superset UI, the BloomAtlas Seasonal Observation Atlas custom chart was selected for dataset `seasonal_observations_538_staging`, rendered 538 recorded observations, filtered `Vitex agnus-castus` to 4, and saved as chart ID 2. It was reopened with the filter and rendered 4; private draft dashboard ID 2 rendered the chart. The filter was then removed, the chart overwritten, and canonical `slice_id=2` reopened with an empty filter and 538 recorded observations (74 query rows). PostgreSQL reported 322 staging groups totaling 538; the original table remained at 266 groups/449. This is private candidate evidence, not a publication decision.

The local `codex/bloomatlas-superset-final` branch registers a custom chart in
Superset 4.1.2. The chart labels its measure as recorded observations and shows
unknown geography and month explicitly. An aggregate export of the private
candidate has 449 observations in 266 groups; PostgreSQL returns the same
total. The frontend build, two model tests and isolated backend setup passed.
The chart picker, Explore render, filtering and reopen now have signed-in
browser evidence for the 538 staging dataset. Final unfiltered save passed; publication remains on HOLD.
[Setup and acceptance steps](../superset/README.md).

## AI candidate branches

PR #23 ranks records from World Explorer's Grafana DataFrame and passed its
targeted tests, offline label-retrieval evaluation, and previously recorded combined browser acceptance. PR #24 expands sourced Story content and Oracle baseline/ablation
tests; the same combined browser acceptance is recorded, while Samira's owner review remains open.
These are draft PRs and their evaluation scores are not ecological accuracy.
