# Candidate release review

The P7.1 package is immutable during this audit. Run `python3 scripts/etl/audit_dataset.py --dataset /absolute/private/dataset --out /absolute/new/private/report` after verifying the package with the Deno loader. Only public iNaturalist observation identifiers and Commons file titles are queried. No raw API replies, changed coordinates or credentials are persisted. A mismatch or unavailable source is HOLD, not a replacement record. Network failures do not imply a revoked license. Three consecutive iNaturalist request/response failures stop further iNaturalist requests; remaining records are HOLD.

- `summary.json`: aggregate evidence, safe to review without credits or coordinates.
- `audit.private.json`: per-record reasons, including unresolved geography, kept outside Git.
- `ATTRIBUTION.draft.md`: draft credits and provider citations; not approved for redistribution.

Current iNaturalist license codes are compared separately for observations and photos. Exact license versions remain pending: verify the license link on each original observation and photo page or another authoritative record-specific source. Commons metadata checks compare current title, license URL, author, credit, dimensions and preview identity. Visual correctness still requires review. Name-origin text requires source/rights review; link availability alone is insufficient. Unknown geography is retained; no nearest-point or country-to-biome inference. Natural Earth terms: https://www.naturalearthdata.com/about/terms-of-use/ . iNaturalist license guidance: https://help.inaturalist.org/en/support/solutions/articles/151000175695 . Commons API: https://www.mediawiki.org/wiki/API:Imageinfo .

No automatic publication, no automatic edits to any collection, no plugin changes. The next release gate must account for both approval and the current UI's candidate-specific status contract.
