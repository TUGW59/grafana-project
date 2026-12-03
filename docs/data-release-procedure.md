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
owner decision and complete ACCEPT inventory. The current package remains
on HOLD pending human review. CATS and public distribution each require
their own Story/Oracle, provider terms, privacy and attribution receipts.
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

### Evidence assessment and scope gate

Review generation adds `review-assessment.private.json`, with one entry per
ledger record. It binds suggestions to the candidate manifest and source
audit, flags upstream exceptions, and carries gallery licence hints only
when the recorded exact version and canonical URL match. The decision CSV
and ledger retain PENDING. Observation and photo licence versions, image
identity and independent Story summaries require human review.

The scope gate accepts `local_review`, `cats_distribution` and
`public_distribution`. Local review reports structural completion only.
Distribution requires a scope-specific human owner decision for the exact
package and fully accepted ledger. Supply the decision SHA-256 obtained from
the responsible owner through an independently authenticated channel as
`--trusted-decision-sha256`. A digest calculated from an unverified decision
file is insufficient proof of approval.

For distribution, provide `--evidence-dir` containing
`story-oracle-rights.json`, `provider-terms.json`, `privacy-review.json`
and `attribution-review.json`. Each receipt contains schemaVersion 1, its
category (`story_oracle`, `providers`, `privacy` or `attribution`), the
requested scope, manifestSHA256 and ledgerSHA256, approval status, actual
reviewer, checkedAt, evidenceNote citing the reviewed materials, and
blockers. The owner decision binds these files by SHA-256 in
`evidenceSHA256` and declares any blockers. The gate reports verification
for the requested scope and leaves the candidate package untouched. Running
the gate does not export a package, publish material, or submit work.

### Review a group

Start with the generated `review.html`. Individual exceptions and name
origins appear first. Each eligible batch shares a species, record category and
stored licence. The group ID binds every member to the exact package and audit.
Review all source links before recording a group decision. Use
`prepare_review.py apply-group --help` for the required reviewer, timestamp,
exact licence, changes and evidence fields. The command writes a new ledger
with group membership and the previous ledger digest. Groups containing
existing decisions use the individual CSV workflow.

### Build a delivery bundle

`python3 scripts/etl/build_delivery.py --ref HEAD --out /private/bloomatlas-source.zip`
packages the named Git commit, Docker configuration, provisioning, dependency
locks, documentation and synthetic fixtures with a SHA-256 inventory.
The default source-only scope never reads a private data package.

For an approved distribution add `--scope cats_distribution` or
`--scope public_distribution`, the candidate `--dataset`, reviewed
`--ledger`, authenticated owner `--decision`, `--evidence-dir` and
`--trusted-decision-sha256`. The decision must also bind the exact Git
`sourceCommit` and `runtimeSHA256`. Put `runtime-acceptance.json` in the
evidence directory. It records the scope, sourceCommit, manifestSHA256,
reviewer, checkedAt, evidenceNote and PASS results for cleanInstall, world,
story, customDatasource, infinity and replay. The builder reruns the gate
and verifies the packaged bytes.
Approved data and its attribution CSV are written to the ZIP. The private
review ledger and owner evidence stay outside it. The bundle builder does
not upload files or submit coursework.
