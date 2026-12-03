# BloomAtlas candidate dataset package (P7.1)

This package is for **local candidate review**, not publication approval. It is kept outside Git. Existing panel source and DataFrame schemas are unchanged. Do not publish the three input collections until release review.

The package contains `manifest.json`, `bloomatlas.json`, `name-origins.json`, `gallery.json`. The manifest records schema version 1, candidate status, package/snapshot versions, collection counts and SHA256 of each JSON input. Hashes check consistency, not provenance, authenticity or licensing. Attribution stays in the original inputs; final ATTRIBUTION.md and release status are P7.2 work.

The D-core tools add a **private review sidecar**, not a fourth runtime input:
`review-ledger.json` binds every required rights-review row to the exact package
hashes and `release-decision.json` binds an owner decision to that ledger. Both
must remain outside Git and default to HOLD. Neither changes candidate status,
dashboard text, loader behaviour or publication state.

From repository root, for a previously reviewed private package directory:

```bash
deno run --allow-read="$DATASET" api/src/preview.ts --dataset-dir "$DATASET" --check
```

`--check` validates all inputs without binding any port. The new root Compose configuration accepts `BLOOMATLAS_DATASET_DIR` (absolute external directory) and `BLOOMATLAS_UID`/`BLOOMATLAS_GID` for read permissions. No automatic download, fictional-data fallback or publication. The legacy single-snapshot argument still requires the two local seed files at the old paths; old deploy profiles are for historical review, not the recommended install path. Docker/runtime CI and full clean installation are P7.3 gates.
