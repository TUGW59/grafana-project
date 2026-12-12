"""Combine private place-scoped candidates for species already in a baseline package."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path

from audit_dataset import load_package
from enrich_candidate import audit


def combine(baseline_dir, collection_dirs):
    _, baseline, _, _ = load_package(baseline_dir)
    canonical = {row['scientificName']: row['id'] for row in baseline['species']}
    if len(canonical) != len(baseline['species']):
        raise ValueError('Ambiguous baseline scientific names')
    species, observations, attributions, reports, places = {}, {}, {}, [], []
    for folder in collection_dirs:
        snapshot = json.loads((folder/'inat.candidate.json').read_text())
        evidence = json.loads((folder/'inat.evidence.json').read_text())
        audit(snapshot, evidence)
        if evidence.get('status') != 'candidate_not_published' or type(evidence.get('placeId')) is not int:
            raise ValueError('Expected place-scoped candidate: ' + str(folder))
        mapping = {}
        for row in snapshot['species']:
            sid = canonical.get(row['scientificName'])
            if sid is None:
                raise ValueError('New species needs Story/gallery/Oracle curation: ' + row['scientificName'])
            mapping[row['id']] = sid
            species[sid] = {**row, 'id': sid}
        for row in snapshot['observations']:
            sid = mapping[row['speciesId']]
            merged = {**row, 'speciesId': sid}
            previous = observations.setdefault(row['id'], merged)
            if previous != merged:
                raise ValueError('Conflicting observation ID: ' + row['id'])
        for row in evidence['attributions']:
            previous = attributions.setdefault(row['observationId'], row)
            if previous != row:
                raise ValueError('Conflicting attribution: ' + row['observationId'])
        reports.extend({**row, 'placeId': evidence['placeId']} for row in evidence['species'])
        places.append({'placeId': evidence['placeId'], 'sourceUrl': evidence['placeSourceUrl'],
                       'candidateObservations': len(snapshot['observations'])})
    if len({x['placeId'] for x in places}) != len(places) or not observations:
        raise ValueError('Duplicate places or no candidate observations')
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    rows = sorted(observations.values(), key=lambda x: x['id'])
    version = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:12]
    result = {'manifest': {'dataVersion': 'place-gap-candidate-' + version, 'mode': 'verified',
                           'generatedAt': now, 'sourceVersions': {'iNaturalist': 'API v1; place-scoped collection ' + now}},
              'species': list(species.values()), 'observations': rows}
    report = {'status': 'candidate_not_published', 'accessedAt': now, 'requestedSpecies': len(reports),
              'placeScopes': places, 'species': reports, 'attributions': list(attributions.values()),
              'limitations': ['Existing catalogue species only', 'No country or biome inferred from place ID',
                              'Observation month is not flowering evidence', 'Exact rights review pending']}
    audit(result, report)
    return result, report


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--collection', type=Path, action='append', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    result, report = combine(args.baseline, args.collection)
    args.out.mkdir(parents=True, exist_ok=False, mode=0o700)
    (args.out/'inat.candidate.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    (args.out/'inat.evidence.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(len(result['species']), 'existing species;', len(result['observations']), 'candidate observations;', len(report['placeScopes']), 'places')


if __name__ == '__main__':
    main()
