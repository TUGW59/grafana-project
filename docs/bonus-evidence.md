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
| Superset custom chart | Local `codex/bloomatlas-superset-final` source checkpoint and a 506-observation private aggregate CSV (295 groups; recorded observation month, not flowering evidence) | Source checkpoint preserved; the 506 CSV was reconciled to its manifest but not loaded into the running Superset database | Source-only push/CI approval, 506 snapshot chart picker, Explore, render, save/reopen and filter browser evidence |
| Third panel / YouTube | Outside current delivery scope or awaiting publication | NOT TESTED | Instructor rubric and publication decision |

Identify Replay as historical and the candidate dataset as awaiting publication approval in the demo.

## Superset acceptance gate

The local Superset source checkpoint is on `codex/bloomatlas-superset-final`
with isolated Compose ports and volumes. Its custom observation-month ×
continent chart uses BloomAtlas observation counts, preserves unknown geography,
shows the student's name, and labels the measure as recorded observations.

Accept the plugin after a clean independent build and install, chart selection
in Superset, browser render and student credit, cell totals reconciled against
the shared data, and empty/error checks. A dashboard assembled with stock
charts is outside this criterion. The 506-row snapshot has not been loaded or
accepted in the Superset browser.

The local 506-observation aggregate export contains 295 groups and a single
source snapshot/manifest. Keep it private while rights review is pending.
[Superset visualization plugin guide](https://superset.apache.org/developer_portal/contributing/howtos/)

Observation Match reads World Explorer's existing observation and species
frames. Its evaluation and Oracle's species-profile benchmark remain separate;
new Türkiye species cannot be claimed as Oracle-ready until the Story owner
reviews sourced profiles and the combined UI is accepted.
