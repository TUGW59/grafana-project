# Observation Match

World Explorer ranks observations in the current Grafana DataFrame. It omits
the selected record, other records of the same species and duplicates.
Matching features are reported with comparable weight coverage. Biome has
weight 5, continent 2 and cyclic observation month 3. Unknown values cannot
increase the score. An eligible pair has at least two comparable features
and a positive score. The recommendation selects the existing record in the
map, Trail and Specimen Stage.

Run `node scripts/release/evaluate-observation-match.cjs /private/candidate/bloomatlas.json`
with the World plugin dependencies installed. The local candidate has 449
observations, 428 with a known ecoregion. 341 have a different-species peer
with the same ecoregion and qualify for this exploratory check. Ecoregion is
omitted from ranking. Biome-only uses exact biome and stable ID order; random
metrics are expectations for sampling without replacement. Scores below
aggregate queries equally and use three recommendation slots.

| Ranking | Hit@3 | Precision@3 | Queries with any suggestions |
|---|---:|---:|---:|
| Full | .545 | .325 | 1.000 |
| Without biome | .279 | .132 | .988 |
| Without continent | .252 | .105 | 1.000 |
| Without month | .537 | .313 | .988 |
| Biome only | .235 | .088 | 1.000 |
| Random | .069 | .024 | 1.000 |

The evaluation excludes the query species from each candidate set. Biome and
ecoregion come from related geographic classification, so the benchmark is
an exploratory proxy and may favour geography. The catalogue is curated,
and observation month reflects sampling. The result does not predict
flowering, abundance or species identity.
