# Bonus evidence matrix — candidate, not awarded points

The old tracking document lists indicative rubric values; the current official CATS brief and due date were not available in this handoff. Ask the instructor to apply the actual rubric. `PASS` below means source/historical technical evidence, never guaranteed bonus credit.

| Criterion | Code and actual behavior | Evidence and current status | Remaining proof |
|---|---|---|---|
| Existing datasource usage | Infinity provisioning and dashboard targets | Grafana queried the 449-row candidate, returned 200 World rows with the full total and fetched the exact Story observation | Approved demo capture |
| Datasource operations | `api/src/app.ts` applies continent, biome, month and species filters; the API carries totals and exact IDs | Expanded Grafana queries and pagination regression | Approved demo capture |
| Panel operations | World map, cluster/zoom, Trail/Stage, Insights/Compare, Replay and Story gallery/navigation | Browser checked filters, map navigation, Insights, Compare and Replay on the 449-row candidate. All 19 new Story routes and filtered returns passed. | Approved demo capture |
| Additional panel | Two custom panel plugins are included; rubric interpretation of “additional” is not confirmed | Source PASS; category eligibility HOLD | Current instructor rubric |
| Historical Replay | `api/src/replay.ts`; `ObservationReplay.tsx` plays a recorded sequence | Browser Play/Pause/Resume/Reset and filter cleanup passed with 169 candidate observations and a 301-row fixture | Historical demonstration |
| Live WebSocket | `api/src/live.ts`; `LiveObservations.tsx` shows iNaturalist activity counts | PR #18 received a real update aggregate. Expanded acceptance received live polling status with no new event during its window. | Activity depends on the provider and catalogue taxa |
| Bloom Oracle / AI | Story `bloomOracle.ts`, `oracleBenchmark.ts`, `docs/ai-evaluation.md`; weighted feature similarity | Expanded candidate has 30 profiles and 24 eligible genus benchmark queries | Story owner review for the six additional profiles |
| GitHub | `.github/workflows/ci.yml`; repo URL in README | PRs #16–#19 merged after CI and acceptance | Final Story integration review |
| Tests and docs | Both panels, datasource, Deno, Python ETL and Compose CI | Clean candidate installation and browser regression | Publish evidence after review |
| Custom datasource | `plugins/tugcetopuz-bloomatlasdata-datasource`; typed frontend queries over the signed-in Grafana proxy | PR #16 passed Save & Test and baseline browser DataFrame parity. Expanded World shows all 449 matching observations | Approved demo capture |
| Third panel / YouTube | Outside current delivery scope or awaiting publication | NOT TESTED | Instructor rubric and publication decision |

Identify Replay as historical and the candidate dataset as awaiting publication approval in the demo.
