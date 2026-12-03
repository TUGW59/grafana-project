# Source inventory and review boundaries

| Source | Used for | Runtime policy | Review status |
|---|---|---|---|
| iNaturalist | Observation metadata and optional observation media | Snapshot only; no panel-time provider query | Per observation and photo: HOLD until exact terms/licence/credit review |
| Wikimedia Commons | Reference gallery media metadata | Snapshot only | Per file: HOLD until visual and attribution review |
| Kew POWO / WCVP | Taxonomy/reference links | Normalized selected fields only | Provider terms and source versions must be recorded |
| Natural Earth / RESOLVE | Geography enrichment/context | No inferred replacement for null values | Distribution/version and boundary suitability review required |

Observation licences and photo licences are different review records. A source
URL or a licence code alone is insufficient evidence of a specific licence
version. Precise coordinates, observer identities, private audit logs and raw
provider replies are not included in shareable summaries.

No inferred licence version; exact canonical licence URL/name and attribution
must be checked. A name-origin OWN_SUMMARY declaration records the independent
wording review, not a license grant from the source. Geographic nulls are kept.
