# BloomAtlas — Final project report (candidate release)

SEN0415 Advanced Web Programming · Tuğçe Topuz (World Explorer), Samira Porduğan (Flower Story) · 5 December 2026

## 1. Purpose and scope

BloomAtlas explores sourced flower observations in Grafana. World Explorer shows a map with continent, biome, month and species filters; the selected observation is synchronized across a map, an Observation Trail and a Specimen Stage. Insights summarizes matching records and Compare contrasts selected observations. Flower Story presents the chosen species with observational photographs and credits, a reference gallery, name origin, regional flowering, cultural notes and source links. Dashboard navigation carries species/observation identifiers and the filter context back to World Explorer. The expanded candidate contains 449 observations of 30 species, 30 name-origin drafts and 60 gallery entries. It retains the earlier 169 observation rows. Country and continent are resolved for 432 of 449 observations. Biome and ecoregion are resolved for 428 of 449.

## 2. Technical design

The two custom Grafana panel plugins are written in React/TypeScript. A Deno REST API exposes metadata, species, observations, filters, stories and gallery rows. Infinity and BloomAtlas Data both query the API. BloomAtlas Data retrieves complete version-checked pages, while Infinity displays a bounded page with the server total. The Story query scopes the observation to the exact species and observation IDs. The private manifest binds the three data files by hash and records collection sizes. Docker Compose builds three plugins, provisions both dashboards and mounts the package read-only. Replay streams the most recent eligible snapshot observations with Play, Pause, Resume and Reset. The opt-in live WebSocket separately streams aggregate iNaturalist activity for catalogue taxa, with a visible timestamp and connection status.

## 3. Verification and limitations

The earlier 301-row fixture verified navigation beyond the first 200 results. The expanded package passed the API contract loader and metadata review for all 449 observations and 60 gallery files. A clean Docker project on the same machine started with fresh volumes, all three plugins and both dashboards. Chromium verified exact observation navigation, the name origin, gallery and Oracle for all 19 new taxa, then returned with the original filters. In one local Chromium run the initial World view rendered in about 1.6 seconds with 24 map markers and 25 Trail rows. The live feed delivered a successful iNaturalist polling status on the expanded catalogue. No new event arrived in that observation window. A previous accepted run captured a real update over WebSocket.

Bloom Oracle explains weighted matches from named Kew profiles. The original benchmark uses a curated 24-profile catalogue, and the expanded candidate uses 30 profiles. The expanded benchmark has a relevant same-genus peer for 24 of the 30 queries. Weighted ranking achieved 0.958 Hit@3 and 0.403 Precision@3 versus 1.000 and 0.375 for the family baseline. These results describe this catalogue and this relevance definition.

## 4. Sources, rights and conclusion

iNaturalist supplies observations/photos; Kew POWO supplies botanical taxonomy profiles; Wikimedia Commons supplies reference images; RESOLVE Ecoregions and Natural Earth support mapping; per-species links support name origins and regional notes. The application's credits are source-linked. The earlier baseline had 988 PENDING publication decisions; the private 538 candidate has 1190 PENDING and 0 ACCEPT. The short review index groups them by species, while the full hash-bound ledger retains licence, attribution and content evidence. Metadata agreement leaves visual suitability, exact licence terms and owner distribution decisions for review. Public release, CATS submission and the submitted video depend on those decisions. No instructor bonus score is claimed.

## 5. Local finalization checkpoint

On 5 December, the signed-in Grafana 3605 candidate showed 449 observations
and 30 species. Filtering Europe returned 153 observations; adding May returned
12. Observation Trail pagination, Specimen Stage source links, Insights,
Compare, Flower Story navigation/gallery and a 390 px view were checked in the
browser. Historical Replay connected over WebSocket, advanced to 16/200 and
paused. This confirms a historical stream, not live field observations.

The separate local Superset 4.1.2 candidate adds a registered custom chart,
**BloomAtlas Seasonal Observation Atlas — Tuğçe Topuz**. Its SQL aggregate
contains 449 recorded observations in 266 continent/month/species/family
groups. The frontend build, two matrix tests, PostgreSQL reconciliation and
isolated backend login page passed. Chart Picker, Explore rendering, filters
and save/reopen were initially **NOT TESTED**; the 538 staging acceptance below supersedes this status.
Observation month is not evidence of flowering. The candidate lives only on
local branch `codex/bloomatlas-superset-final`; its earlier source-only checkpoint was pushed, while newer local delivery edits await separate approval.

Observation Match (draft PR #23) and the expanded Story/Oracle evaluation
(draft PR #24) retain their code/test evidence and the previously recorded combined browser acceptance. PR #24 still needs Samira's owner review; the newly integrated local final source needs its own focused acceptance. Neither PR was merged. The
source-only local ZIP has a SHA-256 check; the private candidate and rights
ledger are excluded. CATS and public distribution remain separate HOLD gates.

## References and reproducibility

### 6 December 2026 private staging addendum

An isolated Grafana instance rendered the 538-observation/38-species candidate; Türkiye filtering showed 55 observations/11 species. The integrated World build showed Country Coverage (42/195 countries, 26 unresolved), explainable DataFrame-based Observation Match, and Historical Replay progressing 5/55 over WebSocket. A new Vitex observation opened Flower Story with photo, source links, name origin and cultural content. The back link dropped `var-country=TR`; this remains in Samira's handoff. In Superset, a separate staging table contained 322 aggregate groups totaling 538. The custom chart rendered, a Vitex filter returned 4 observations, chart ID 2 reopened, and draft dashboard ID 2 rendered. The filter was removed, chart ID 2 overwritten, and its canonical URL reopened at 538 with empty filters. The original analytics table remained at 266 groups/449. All 1190 rights/content decisions remain PENDING; this addendum does not authorize distribution.

The final immutable private 38/538 editorial revision preserves the observation snapshot and the four earlier gallery image replacements. Seven earlier and thirteen final name-origin drafts now have targeted source-backed wording; Rosa rugosa and Iris rank-2 credits have an editorial identity trail. Their human-readable credits still differ from raw Commons metadata, so both require rights review. The original 538 visual candidate is retained as rollback and demo evidence. The revised package is not a public or CATS deliverable until its manifest-bound rights review and focused acceptance pass.

Project repository: https://github.com/TUGW59/grafana-project · Technical guides: `README.md`, `superset/README.md`, `docs/architecture-release.md`, `docs/release-attribution.md`, `docs/ai-evaluation.md`, `docs/bonus-evidence.md`. Primary source links and credits are recorded with each private candidate item; candidate JSON is deliberately absent from this report and repository.
