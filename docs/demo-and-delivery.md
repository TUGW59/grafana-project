# Demo and final delivery checklist

## Demo script (about 2 minutes)

1. State that BloomAtlas has two Grafana panel plugins and a private, local accepted demo baseline (449 observations, 30 species). A separate 506-observation candidate covers 42 countries; do not present it as browser-accepted or approved for public redistribution.
2. World Explorer: choose a continent, biome, month and species. Show server query results and one marker or cluster; zoom, select an observation, then show matching Trail, Stage, Insights and Compare. Reset filters.
3. Replay: Play, Pause after an event, Resume from its offset, complete and Reset. Change a filter during play to confirm the old socket closes. Say “historical observation replay”, not “live observations”.
4. Open the chosen Flower Story; show photo with attribution, reference gallery, source-linked name origin and regional flowering. Show Bloom Oracle's explanation and its limited benchmark. Return to World Explorer and verify selection/filter context.
5. Show the separate live iNaturalist status and its last successful poll. Show an updated count if provider activity arrives. Close with data coverage and the pending publication review.

Record the screen only after private photo/license review, or use an explicitly labeled synthetic fixture for a public recording. Do not expose the admin password, private package path, raw candidate JSON or developer console headers in a submitted video.

## Delivery gate

| Check | Status |
|---|---|
| Source PRs for Custom Data Source, scale, Live and expanded curation | #16–#19 merged |
| Expanded data and independent Compose install | 30 species and 449 observations validated; three plugins and two dashboards started |
| Expanded Story navigation | 19 new species passed exact observation, origin, gallery, Oracle and filtered return in Chromium |
| WebSocket bonus | Historical Replay qualifies per the instructor. README identifies the observations as recorded. Count Replay and optional Live under one bonus. |
| Expanded live status | Provider polling and browser WebSocket passed; no new event arrived during the expanded acceptance window |
| Local data evidence | 449 observation and 60 gallery metadata matches |
| Rights and content decisions | HOLD — the older 449-row review had 988 pending; the separate 506-row candidate has 1102 pending decisions in 167 groups. No ACCEPT or distribution approval. |
| Story owner review for the expanded Oracle adapter and profiles | Pending |
| CATS delivery, approved screenshots and submitted video | Pending applicable review and submission authorization |
