# Türkiye Story research — local candidate handoff

The supplied `BloomAtlas_Turkiye_Story_Research_v1.json` is a research draft,
not a runtime or publication contract. Run
`scripts/etl/prepare_turkiye_story_research.py` with the private 18-species
collector snapshot, its attribution evidence and the Commons metadata candidate
list. Keep its output outside the repository. The adapter joins exact species
names and 32 observation identities for the eight priority taxa, maps cultural
text and sources to the common Story shape, and leaves undated cultural periods
outside `historicalTimeline`. Its three small unit tests cover identity and
approval-state rejection.

| Gate | Current result |
|---|---|
| Taxon and observation join | Eight exact research names matched to eight collector IDs; four photo-bearing observations each. |
| Story | Eight cultural drafts staged. Six name-origin drafts staged; `Cichorium intybus` and `Trifolium repens` remain unresolved. All require editorial source/content review. |
| Gallery | Commons metadata yielded six candidates per species; select two actual flowers per species and verify the file page, creator and exact license. Titles alone do not establish identity. |
| Oracle | Eight profiles remain to be sourced and reviewed with the Story owner. No Samira plugin source changed. |
| Package and publication | No new species entered the 506-observation candidate. Rights and runtime acceptance remain HOLD. |

For the existing 506-observation candidate, use its one `review_queue.csv` as
the batch decision worksheet. It has 1102 PENDING rows represented by 167
metadata groups and 30 individual name-origin records. `review.html` links
the existing evidence; `prepare_review.py import` validates one completed CSV
against the exact package manifest and writes a new immutable ledger. Do not
fill decisions from metadata matches. Add the eight new species to a later
package and rights queue only after Story, gallery and Oracle gates pass.

The next combined acceptance must bind one immutable package manifest to API,
World, Story, Observation Match, Oracle, Replay/WebSocket and Superset results.
Run it once after package creation; the earlier 449/480 browser acceptances
remain valid as historical checkpoints and are not evidence for a new package.
