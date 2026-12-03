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
| Superset custom chart | Planned observation-month × continent heatmap from shared BloomAtlas data | Planned for the next development phase | A working custom chart plugin displaying the student's name, with separate acceptance evidence |
| Third panel / YouTube | Outside current delivery scope or awaiting publication | NOT TESTED | Instructor rubric and publication decision |

Identify Replay as historical and the candidate dataset as awaiting publication approval in the demo.

## Superset next phase

Start after the critical Grafana delivery gates. Use a separate
`feat/bloomatlas-superset-chart` branch, PR and isolated Docker Compose project
with separate ports and volumes. Build a custom observation-month × continent
heatmap using BloomAtlas observation counts, with explicit unknown geography
and the student's name visible in the chart. Label the measure as recorded
observations.

Accept the plugin after a clean independent build and install, chart selection
in Superset, browser render and student credit, cell totals reconciled against
the shared data, and empty/error checks. A dashboard assembled with stock
charts is outside this criterion. Installation and implementation are deferred
to the next usage window.

Use the official frontend plugin registration workflow. Choose a stable
Superset release and verify the Node, package-manager and lockfile requirements
at that release tag before pinning Compose images. Export only aggregate
observation-month, continent and count columns from an approved snapshot,
keeping unknown continent explicit and recording the source snapshot version.
Start with an openly labelled fixture while rights review is pending.
[Superset visualization plugin guide](https://superset.apache.org/developer_portal/contributing/howtos/)

For Observation Match AI, start with World Explorer's existing observation and
species frames. Rank distinct matching observations using covered fields such
as species, biome, month and region, with self-exclusion, deterministic ties,
missing-value handling and a simple filtering baseline. Keep this separate
from Oracle's species-profile ranking. For Oracle, add only sourced profiles
and evaluate a query split with relevance labels beyond shared genus. Report
coverage and baseline results alongside precision and rank metrics.
