# Demo and final delivery checklist

## Demo script (about 2 minutes)

1. State that BloomAtlas has two Grafana panel plugins and a private, local candidate dataset (33 observations, 11 species). Do not call the sample complete or approved for public redistribution.
2. World Explorer: choose a continent, biome, month and species. Show server query results and one marker or cluster; zoom, select an observation, then show matching Trail, Stage, Insights and Compare. Reset filters.
3. Replay: Play, Pause after an event, Resume from its offset, complete and Reset. Change a filter during play to confirm the old socket closes. Say “historical observation replay”, not “live observations”.
4. Open the chosen Flower Story; show photo with attribution, reference gallery, source-linked name origin and regional flowering. Show Bloom Oracle's explanation and its limited benchmark. Return to World Explorer and verify selection/filter context.
5. Show a deliberate no-results filter and a query error state if the local setup safely allows it. Show the API `/health` and one Infinity query only if useful. Close with limitations and publication HOLD.

Record the screen only after private photo/license review, or use an explicitly labeled synthetic fixture for a public recording. Do not expose the admin password, private package path, raw candidate JSON or developer console headers in a submitted video.

## Delivery gate

| Check | Status as of P8 cloud handoff |
|---|---|
| Updated source, additive diff and guarded local application script | PASS: bundled artifacts, apply on WSL pending |
| Original source inventory and 230 SHA-256 values | PASS: exact match on intake |
| Story source preserved | PASS: byte comparison against source archive |
| Fresh ETL regression | PASS: 33/33 |
| Full Deno/World/Story and CI | NOT TESTED on new P8 changes |
| Isolated 3500/18184 deployment and Grafana/Infinity | HOLD: local WSL script |
| Browser interactions, empty/error flows and navigation | HOLD: local browser acceptance |
| Private dataset license versions, image and story rights | HOLD: manual owner review |
| Official CATS rubric, submission deadline, required upload format | HOLD: verify in CATS |
| PR, merge, public candidate data or video publication | HOLD: user authorization and applicable review |

## PR description draft (do not publish automatically)

**Title:** Harden BloomAtlas release provisioning and replay acceptance

**Summary:** Make root Compose copy public provisioning and dashboards into project-scoped, readable volumes; reset replay on filter state changes; add Replay lifecycle and Compose configuration checks; update release architecture, rights gate, documentation, and bonus evidence. This PR excludes the private candidate package and Flower Story source changes.

**Testing:** Original 230-file SHA-256 manifest matched; Python ETL 33/33 passed in cloud. Prior P7.4 Deno/World/3500 WS and Infinity results are historical. Insert local WSL full-suite/clean-install/browser results and CI run link after execution. **Publication:** HOLD pending 66 exact license versions, 22 visual reviews, 11 story source/rights reviews and owner decision. **Compatibility:** 3400/18183 and 3500/18184; no API schema or dashboard UID change. **Review request:** Samira review for integration without altering her panel sources; confirm rubric and final delivery date.
