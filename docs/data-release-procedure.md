# Local candidate review and release gate

Keep the immutable candidate and previous metadata audit outside Git. Generate a
new private review directory (0700) with:

```bash
python3 scripts/etl/prepare_review.py generate --dataset /private/candidate --audit /private/audit.private.json
```

The previous audit must match package version, payload hashes, counts and record
identities. The generated JSON ledger and editable CSV begin entirely PENDING;
metadata matching is not human approval. The offline HTML has source links and
review instructions. No automatic network requests, data edits or approvals.
Review the source, exact licence, credits, privacy and visual suitability of each
record. Name-origin rows require an OWN_SUMMARY declaration and evidence for
every source, rather than pretending the source article is CC licensed. Do not
enter ACCEPT for unverified claims. Unsupported licence representations remain
HOLD rather than being guessed. Geography reports preserve nulls and flag gaps;
projection sanity checks do not establish a point is on land.

Import edited CSV into a **new** ledger (the original pending ledger must still
match the dataset); then validate it:

```bash
python3 scripts/etl/prepare_review.py import --dataset /private/candidate --original /private/review/review-ledger.pending.json --queue /private/review/review_queue.csv --out /private/review/review-ledger.reviewed.json
python3 scripts/etl/review_decisions.py --dataset /private/candidate --ledger /private/review/review-ledger.reviewed.json --summary-out /private/review/validation.json
```

The release gate requires explicit expected `--scope`, exact hashes, a dated
owner decision and complete ACCEPT inventory. Structural validation does not
establish factual truth or legal permission. **CATS and public distribution
remain hard HOLD** until separate static Story/Oracle, provider terms, privacy,
full attribution and runtime release-evidence checks are designed and verified.
`local_review` is not permission for distribution. Neither tool alters the
candidate UI label or publishes anything. Keep all evidence private. Before
any final runtime deployment, test both dashboards, A–E frames, map selection,
navigation and Replay in a separate environment.
### Extending the observation sample

Use `collect_inat.py --seed <seed.json> --per-species 15 --cache <private-cache> --out <private-output>`.
The seed contains a `species` array with canonical `id` and `scientificName`.
Collection samples four observation-month groups and retains normalized
checkpoints for repeat runs. Reuse the Natural Earth and RESOLVE caches with
`enrich_candidate.py` and `enrich_biome.py`.

For observations of species already covered by the baseline Story and gallery,
run `package_candidate.py --base-package <baseline> --extend-observations
<ecoregion-output> --parent <private-packages>`. This creates a separate
hash-bound package and retains the baseline observations. Then run
`audit_dataset.py` and generate the review ledger for the new package. Add new
species through the full snapshot, Story and gallery package inputs when their
sources are ready.

For new taxa, also pass `--curated-additions <private-json>`. The input contains
`species`, `stories` and `gallery` arrays linked by exact canonical ID and
scientific name. Only taxa covered by this curation enter the package. Provide
the accepted taxonomy URL, family, cited name-origin draft and two source-linked
gallery records for every new species.

For an unchanged baseline, use `--baseline` and `--baseline-audit` together
with `audit_dataset.py`. Machine metadata checks transfer only when the
previous report matches the original package hashes and the exact record is
unchanged. The generated `review_priorities.csv` groups decisions and flags
metadata exceptions by species. The complete ledger still starts PENDING.
