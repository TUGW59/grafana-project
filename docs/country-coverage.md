# Country Coverage candidate

The denominator is 193 UN member states plus the Holy See and State of Palestine (195). Territories are outside this denominator. Zero denotes no country-tagged observation in the current local candidate, never absence of flowers.

`data/reference/countries.v1.json` derives its ISO2, ISO3 and M49 triples from the supplied draft. All 195 triples were checked against the [UN Statistics Division M49 overview](https://unstats.un.org/unsd/methodology/m49/overview/) on 2026-12-05; no mismatches. The draft's baseline observation counts and unreviewed alias candidates are excluded. The runtime only accepts canonical codes, display names, the 37 source labels verified in the existing 449-observation candidate, and `Turkey`/`Turkiye` for `Türkiye`. Unknown and territory labels remain unresolved; no fuzzy or coordinate-based remapping occurs.

`/v1/country-coverage` recalculates counts from the loaded snapshot. `/v1/observations?country=TR` combines with existing filters using AND semantics; `country=__unknown__` selects unresolved rows. The source `country` label is preserved and a derived nullable `countryCode` is added to API and DataFrame rows. No observation, gallery, Story, license, or release status is changed by this feature.

The World Explorer candidate dashboard adds a hidden Grafana `country` variable and Infinity query D for the 195 coverage rows. The custom datasource supports the same filter and a `country-coverage` query. Story links receive `var-country`; PR #24's return helper currently drops it, so Samira's review is needed before claiming full country round-trip acceptance. Replay continues to use selected observation IDs.
