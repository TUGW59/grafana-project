# Data release record

## Release

- Folder: `data/release/` (`manifest.json`, `bloomatlas.json`, `name-origins.json`, `gallery.json`)
- Contents: 38 species, 536 observations, 38 story records, 76 gallery images
- `manifest.json` SHA-256: `4276c40d7ac54d806a08d951c93d42e34ee37c830115300374897867f136ec46`
- The manifest lists the SHA-256 of the other three files. The API refuses to start if any of them changes.
- Approved on 12 December 2026 by Tuğçe Topuz and Samira Porduğan for this public repository and the CATS submission. GitHub and CATS receive the same version.
- The `status` fields keep the value `candidate_not_publication_approved`, because the API and both panels validate it. This record is the publication approval.

## Changes from the 538-observation candidate

- Removed `inat-418190262` (Nelumbo lutea) and `inat-411886664` (Passiflora incarnata). After collection, the observer changed both observations and photos from CC BY to all rights reserved, and the photos left iNaturalist's open data storage.
- The 538-observation candidate is kept privately as a backup. Dated records in other documents, such as the 6 December staging acceptance, refer to that candidate.

## Checks (12 December 2026)

| Check | Result |
|---|---|
| API package check (`preview.ts --check`) | Passed: 38 species, 536 observations, 38 stories, 76 gallery rows |
| Observations against iNaturalist (`scripts/etl/audit_dataset.py`) | All 536 match their licence (CC0 or CC BY), observer, photo licence and credit, open location and research grade |
| Gallery against Wikimedia Commons | 74 of 76 match exactly. Rosa rugosa and Iris versicolor rank 2: the licence matches, and the credit was checked by hand on the Commons file page because the Commons author field is damaged or not machine-readable |
| Name origins and cultural notes | Every text cites its sources with publisher and access date. Compared with 57 of 67 source pages, the longest shared word run is 6 words, so the texts are original short summaries. The 4 texts whose Kew source pages block automated access were checked by hand |
| Clean install (`docker compose up` on a fresh copy) | Three plugins built, both dashboards open without login, Türkiye shows 55 observations and 11 species, Flower Story and Bloom Oracle render, Historical Replay streams over WebSocket, BloomAtlas Data Save & test passes |
| Line endings | `.gitattributes` keeps `data/release/` byte for byte, so a Windows clone keeps the hashes |
