# Data sources, rights and attribution gate

| Collection or content | Source | Current evidence | Release gate |
|---|---|---|---|
| 33 observation records and photographs | iNaturalist, per-record links and credits in private package | P7.2 metadata recheck reported; observation and photo license codes separately checked | Exact version and photo attribution for each of the 66 record/photo licenses require manual confirmation; HOLD |
| 11 species names and taxonomy | Kew POWO links in species records | Candidate linkage and common contract | Check links and attribution per field; HOLD for redistribution decision |
| 22 gallery entries | Wikimedia Commons file pages, author, credit, URL, size, CC BY/CC BY-SA metadata | Metadata audit can compare current values | Review actual image, preview identity and any required share-alike obligations; HOLD |
| 11 name-origin story records | Each record's own source/publisher/access date | Source-linked draft, API schema checks | Verify meaning, rights to paraphrase and accessible citation; HOLD |
| Regional flowering and cultural claims | Per-species links in Story source | Static content with links; data is not inferred from observation date | Verify scope, regional applicability, claim wording and rights; HOLD |
| Biomes and map geography | RESOLVE Ecoregions 2017 and Natural Earth | Sources documented in `docs/BloomAtlas_Veri_Kaynaklari.md` | Keep license/credit and check missing country/biome against original records only; HOLD for unresolved fields |

The private data package is excluded from this source ZIP. Counts are from the previous WSL candidate, not from a new cloud read. For local repeatable review use `python3 scripts/etl/audit_dataset.py --dataset "$BLOOMATLAS_DATASET_DIR" --out "$PRIVATE_REPORT_DIR"` after the loader check. The output contains a private per-record audit; do not add it to the repository or public report. Do not infer a country or biome from nearby coordinates. An audit showing metadata match is not a redistribution approval. No real dataset was added to the deliverables.
