# BloomAtlas - Samira final source handoff

## Source and private data boundary

Local source candidate: codex/bloomatlas-final-candidate at 1e1bb39 (later documentation checkpoint may advance this ref). The source-only ZIP contains World, the existing Story plugin baseline, BloomAtlas Data, API, Superset chart, docs and synthetic fixtures. It does not contain the private candidate, passwords, review ledger or PR #24 unapproved source.
Final private data candidate: /home/tugce/.bloomatlas/expansion-20261205/dataset-candidate-qaz5o9m3; manifest SHA-256 8d118f7e11c056c3120d3bbbfcac5f123359e58a395c32e50c274b25052872ca. It has 38 species, 538 observations, 38 Story rows and 76 gallery rows. Older candidates remain rollback points. Transfer of private data to another person or computer requires separate rights and scope approval.
Human rights session: /home/tugce/.bloomatlas/expansion-20261205/rights-final-validated-session-20261206/DECISION_SESSION.md. All 1190 claims are PENDING; 0 ACCEPT. CATS and public decisions are separate. The 12-record demo fixture is synthetic technical data only.

## Samira owner actions (PR #24 remains separate)

1. Review the eight Oracle and botanical/cultural profile candidates in the private turkiye-story-priority8-complete-v2.candidate.json and turkiye-story-priority8-oracle.candidate.json files. Bind only supported claims to the existing Story plugin data contract, or record a reasoned rejection. Preserve source URLs, access dates, draft status and missing-content fallback. Do not infer flowering or medical claims from observation month.
2. Read common Story content through GET /v1/story-content and GET /v1/story-content/:speciesId. culturalStory has text, scope, status and sources; historicalTimeline has year, text, status and sources. The 38 name-origin rows have source-backed editorial drafts after targeted revision, but rights approval is still pending.
3. Add country to the existing worldReturnUrl allowlist in PR #24. World sends var-country=TR into Story; the current back link drops it, and a browser round-trip returned Country=All. Test TR and selected observation preservation, and reject unrelated query parameters.
4. Review Rosa rugosa rank 2 and Iris versicolor rank 2 visual credits in the final candidate. The API serves Rosa artist Kamil Porembinski and Iris artist Danielle Langlois with pending status, but the final changed-gallery browser view was blocked by a transient response error. Raw Commons author fields are damaged/abbreviated; editorial evidence is in the private editorial-evidence-qaz5o9m3.json. Do not treat the human-readable credit as legal approval.
5. Run a focused Flower Story browser acceptance with an approved local data package: selected species/observation, source links, photo/gallery credit, botanical/cultural fallback, Oracle explanation, and Story-to-World country return. World 538/38, TR 55/11, Country Coverage, Observation Match and Historical Replay already passed in the isolated final source build. No PR merge is authorized by this handoff.

## Run and delivery

See the source ZIP README.md and the adjacent KURULUM.md in the Windows Downloads handoff folder. Use an isolated Compose project and a separately approved private package. Source-only code may be reviewed independently of data rights. Public screenshots, video, YouTube, GitHub push/merge and CATS upload each retain their own authorization gate.
