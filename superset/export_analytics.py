"""Prepare a local SQL seed with aggregate observation counts and no observer data."""
import argparse
import csv
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts/etl'))
from audit_dataset import load_package


def export(dataset, output):
    manifest, snapshot, _, _ = load_package(dataset)
    species = {row['id']:row for row in snapshot['species']}
    totals = Counter()
    version = snapshot['manifest']['dataVersion']
    for row in snapshot['observations']:
        taxon = species[row['speciesId']]
        month = row.get('observationMonth')
        if month is not None and (type(month) is not int or not 1 <= month <= 12):
            raise ValueError('Unexpected observation month')
        totals[(row.get('continent') or 'Unknown', month or 0, taxon['scientificName'],
                taxon.get('family') or 'Unknown', version)] += 1
    if sum(totals.values()) != manifest['counts']['observations']:
        raise ValueError('Observation count does not match the package manifest')
    with output.open('x', encoding='utf-8', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['continent', 'observation_month', 'species', 'family', 'snapshot_version',
                         'observation_count', 'snapshot_sha256'])
        for row, count in sorted(totals.items()):
            writer.writerow([*row, count, manifest['files']['bloomatlas.json']])
    print(f'Local aggregate: {sum(totals.values())} observations in {len(totals)} groups · {version}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(__doc__)
    p.add_argument('--dataset', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    if args.dataset.resolve() in args.out.resolve().parents:
        p.error('Keep the aggregate outside the immutable package')
    export(args.dataset, args.out)
