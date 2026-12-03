# ADR-014 · Scale the candidate atlas with bounded queries

The collection target is 30–40 species with complete Story and gallery coverage
and 300–600 licensed observation candidates. A raw observation shortlist and a
validated runtime package have separate counts. Keep the existing candidate
as a baseline and require the same rights review for each new package.

`GET /v1/observations` and `GET /v1/species` retain the 200-row limit and include
the snapshot version. The custom datasource reads successive pages up to
2,000 rows. It rejects short pages, repeated IDs and inconsistent result sets.
Unsubscribing cancels the pending Grafana request. Infinity displays the first
200 matching observations with the server total. World Explorer retains the
selected observation on return through a stable focus parameter. Flower Story
queries the selected species and optional exact observation using frame B.

The Observation Trail renders at most 25 entries per page. Historical Replay
uses at most 200 displayed observations, with its subset identified in the panel.
Story and gallery collections continue to require exact species coverage.
