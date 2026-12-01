# Bonus evidence matrix — candidate, not awarded points

The old tracking document lists indicative rubric values; the current official CATS brief and due date were not available in this handoff. Ask the instructor to apply the actual rubric. `PASS` below means source/historical technical evidence, never guaranteed bonus credit.

| Criterion | Code and actual behavior | Evidence and current status | Remaining proof |
|---|---|---|---|
| Existing datasource usage | `provisioning/datasources/infinity.yaml`, `dashboards/*.json`; Infinity HTTP → Deno → DataFrames | Historical P7.4 two-dashboard A/B/C/D/E smoke PASS | Fresh clean install and browser capture HOLD |
| Datasource operations | `api/src/app.ts` server filtering; dashboard continent, biome, month and species variables | Historical combined filter/Infinity smoke PASS | Change each dropdown in browser and inspect queries HOLD |
| Panel operations | World map, cluster/zoom, Trail/Stage, Insights/Compare, Replay and Story gallery/nav/options in `plugins/*/src` | World 36 Jest and Story earlier recorded tests PASS as historical evidence | Real interaction and responsive capture HOLD |
| Additional panel | Two custom panel plugins are included; rubric interpretation of “additional” is not confirmed | Source PASS; category eligibility HOLD | Current instructor rubric |
| WebSocket | `api/src/replay.ts`; `ObservationReplay.tsx` plays a recorded sequence | Historical 33 ordered events and 3500-origin smoke PASS | 3500 browser Play/Pause/Resume/Reset and filter cleanup HOLD |
| Bloom Oracle / AI | Story `bloomOracle.ts`, `oracleBenchmark.ts`, `docs/ai-evaluation.md`; weighted feature similarity, no trained classifier | Source and earlier benchmark evidence PASS as historical | Live UI, explanation and honest benchmark discussion HOLD |
| GitHub | `.github/workflows/ci.yml`; repo URL in README | Historical PRs in tracking file; new P8 CI NOT TESTED | User-approved commit/PR and green remote run HOLD |
| Tests and docs | Both plugin suites, Deno tests, Python ETL, README and architecture | 33 Python tests PASS fresh; others historical | Run local full suite and new CI HOLD |
| Third panel/custom datasource/YouTube | Not implemented or linked | NOT TESTED / not claimed | Do not claim points |

Third panel and custom datasource add major scope and integration risk to a still-unapproved release; no new implementation was justified. On demo, identify replay as historical and the candidate dataset as not publication approved.
