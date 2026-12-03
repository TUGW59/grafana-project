# BloomAtlas — Final project report (candidate release)

SEN0415 Advanced Web Programming · Tuğçe Topuz (World Explorer), Samira Porduğan (Flower Story) · 3 December 2026

## 1. Purpose and scope

BloomAtlas explores sourced flower observations in Grafana. World Explorer shows a map with continent, biome, month and species filters; the selected observation is synchronized across a map, an Observation Trail and a Specimen Stage. Insights summarizes matching records and Compare contrasts selected observations. Flower Story presents the chosen species with observational photographs and credits, a reference gallery, name origin, regional flowering, cultural notes and source links. Dashboard navigation carries species/observation identifiers and the filter context back to World Explorer. The expanded candidate contains 449 observations of 30 species, 30 name-origin drafts and 60 gallery entries. It retains the earlier 169 observation rows. Country and continent are resolved for 432 of 449 observations. Biome and ecoregion are resolved for 428 of 449.

## 2. Technical design

The two custom Grafana panel plugins are written in React/TypeScript. A Deno REST API exposes metadata, species, observations, filters, stories and gallery rows. Infinity and BloomAtlas Data both query the API. BloomAtlas Data retrieves complete version-checked pages, while Infinity displays a bounded page with the server total. The Story query scopes the observation to the exact species and observation IDs. The private manifest binds the three data files by hash and records collection sizes. Docker Compose builds three plugins, provisions both dashboards and mounts the package read-only. Replay streams the most recent eligible snapshot observations with Play, Pause, Resume and Reset. The opt-in live WebSocket separately streams aggregate iNaturalist activity for catalogue taxa, with a visible timestamp and connection status.

## 3. Verification and limitations

The earlier 301-row fixture verified navigation beyond the first 200 results. The expanded package passed the API contract loader and metadata review for all 449 observations and 60 gallery files. A clean Docker project on the same machine started with fresh volumes, all three plugins and both dashboards. Chromium verified exact observation navigation, the name origin, gallery and Oracle for all 19 new taxa, then returned with the original filters. In one local Chromium run the initial World view rendered in about 1.6 seconds with 24 map markers and 25 Trail rows. The live feed delivered a successful iNaturalist polling status on the expanded catalogue. No new event arrived in that observation window. A previous accepted run captured a real update over WebSocket.

Bloom Oracle explains weighted matches from named Kew profiles. The original benchmark uses a curated 24-profile catalogue, and the expanded candidate uses 30 profiles. The expanded benchmark has a relevant same-genus peer for 24 of the 30 queries. Weighted ranking achieved 0.958 Hit@3 and 0.403 Precision@3 versus 1.000 and 0.375 for the family baseline. These results describe this catalogue and this relevance definition.

## 4. Sources, rights and conclusion

iNaturalist supplies observations/photos; Kew POWO supplies botanical taxonomy profiles; Wikimedia Commons supplies reference images; RESOLVE Ecoregions and Natural Earth support mapping; per-species links support name origins and regional notes. The application's credits are source-linked. The 988 individual publication decisions remain PENDING. The short review index groups them by species, while the full hash-bound ledger retains licence, attribution and content evidence. Metadata agreement leaves visual suitability, exact licence terms and owner distribution decisions for review. Public release, CATS submission and the submitted video depend on those decisions. No instructor bonus score is claimed.

## References and reproducibility

Project repository: https://github.com/TUGW59/grafana-project · Technical guides: `README.md`, `docs/architecture-release.md`, `docs/release-attribution.md`, `docs/ai-evaluation.md`, `docs/bonus-evidence.md`. Primary source links and credits are recorded with each private candidate item; candidate JSON is deliberately absent from this report and repository.
