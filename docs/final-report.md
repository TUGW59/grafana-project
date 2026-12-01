# BloomAtlas — Final project report (candidate release)

SEN0415 Advanced Web Programming · Tuğçe Topuz (World Explorer), Samira Porduğan (Flower Story) · 1 December 2026

## 1. Purpose and scope

BloomAtlas explores sourced flower observations in Grafana. World Explorer shows a map with continent, biome, month and species filters; the selected observation is synchronized across a map, an Observation Trail and a Specimen Stage. Insights summarizes matching records and Compare contrasts selected observations. Flower Story presents the chosen species with observational photographs and credits, a reference gallery, name origin, regional flowering, cultural notes and source links. Dashboard navigation carries species/observation identifiers and the filter context back to World Explorer. The candidate sample used in prior local testing contains 33 observations of 11 species, 11 story records and 22 gallery entries. The collection is intentionally small and has not been approved for public redistribution.

## 2. Technical design

The two custom Grafana panel plugins are written in React/TypeScript. A Deno REST API exposes metadata, species, observations, filters, stories and gallery rows. Grafana Infinity queries the API and delivers DataFrames to the panels; filters are applied by the API, not merely to client-side display. The private package consists of a manifest plus three JSON inputs stored outside the repository. The loader verifies hashes, counts and shared contracts before serving; invalid or missing data fails closed. The World replay feature opens a WebSocket for a selected set of known observation IDs and sends ordered historical events at 400 ms intervals. Pause/resume uses an offset; the socket closes on reset, filter change and view removal. It is historical replay, not a live naturalist feed. The root Compose release profile builds plugin artifacts, starts the API with a healthcheck and copies public Grafana provisioning into project-scoped readable volumes. The private package is mounted read-only. Supported local port pairs are Grafana/API 3400/18183 and 3500/18184.

## 3. Verification and limitations

The incoming handoff had 230 source files matching their SHA-256 manifest. Earlier local logs report 30 Deno API tests, 36 World Jest tests, a successful World build, 33 ordered WebSocket events with complete/resume/rejection cases, and Infinity identity queries for both dashboards on the 3500 environment. These were historical results before this P8 handoff. In the cloud, 33 Python ETL tests passed after the source changes. Replay lifecycle tests and Compose validation were added but require the WSL Node/Docker toolchain; no new full-suite pass is claimed. The local isolated install, fresh CI, real 3500 browser navigation, graphical correctness, and empty/error interaction paths remain acceptance gates. Bloom Oracle applies an explainable weighted nearest-neighbor score to documented feature profiles. Its small, curated proxy benchmark is not independent biological validation or a trained species classifier.

## 4. Sources, rights and conclusion

iNaturalist supplies observations/photos; Kew POWO supplies botanical taxonomy profiles; Wikimedia Commons supplies reference images; RESOLVE Ecoregions and Natural Earth support mapping; per-species links support name origins and regional notes. The application's credits are source-linked. Earlier metadata audits are insufficient for public redistribution: exact versions for 66 observation/photo licenses, 22 gallery visual checks and 11 story content/rights checks remain HOLD. Missing geography is kept unknown until independently evidenced. The next steps are one guarded WSL application and clean acceptance run, manual source rights review, confirmation of the current CATS rubric/deadline, and a user-approved PR and submission. No exact instructor bonus score is claimed.

## References and reproducibility

Project repository: https://github.com/TUGW59/grafana-project · Technical guides: `README.md`, `docs/architecture-release.md`, `docs/release-attribution.md`, `docs/ai-evaluation.md`, `docs/bonus-evidence.md`. Primary source links and credits are recorded with each private candidate item; candidate JSON is deliberately absent from this report and repository.
