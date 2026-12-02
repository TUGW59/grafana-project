# BloomAtlas data architecture

The runtime is a read-only, immutable local candidate package: `manifest.json`,
`bloomatlas.json`, `name-origins.json`, and `gallery.json`. The existing Deno
API checks the three payload hashes before serving them. Infinity remains the
active datasource for both dashboards.

Candidate integrity is not publication approval. Data collection, human rights
review, owner decision, distribution, and runtime are separate stages. A local
review ledger must bind to the exact manifest and payload hashes. A release
decision binds again to the ledger hash and one scope: `local_review`,
`cats_distribution`, or `public_distribution`. A changed package invalidates
both documents.

No script in this repository silently collects, replaces, publishes, or alters
candidate data. Exact licences, attribution, privacy, visual suitability, and
static Story/Oracle claims remain human review obligations.

The first hardened D-core increment generates a pending inventory bound to the
prior metadata audit and rejects invalid row identities, licence/version pairs,
credits, types and timestamps. `local_review` checks are structural only;
`cats_distribution` and `public_distribution` remain explicitly blocked until
remaining evidence and runtime compatibility are implemented.
