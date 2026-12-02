"""Offline geometry sanity checks; this never infers or writes geographic data."""
import argparse
import json
from pathlib import Path

from audit_dataset import load_package

WIDTH, HEIGHT = 960, 480


def project(latitude: float, longitude: float) -> tuple[float, float]:
    return ((longitude + 180) * WIDTH / 360, (90 - latitude) * HEIGHT / 180)


def check(snapshot: dict) -> dict:
    issues, gaps = [], []
    for row in snapshot['observations']:
        lat, lon = row.get('latitude'), row.get('longitude')
        if type(lat) not in (float, int) or type(lon) not in (float, int) or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            issues.append({'id': row.get('id'), 'issue': 'invalid_coordinate'})
            continue
        x, y = project(lat, lon)
        if not 0 <= x <= WIDTH or not 0 <= y <= HEIGHT:
            issues.append({'id': row['id'], 'issue': 'projection_out_of_bounds'})
        missing = [key for key in ('country', 'continent', 'biome', 'ecoregion') if row.get(key) is None]
        if missing:
            gaps.append({'id': row['id'], 'speciesId': row['speciesId'], 'missing': missing, 'projected': {'x': round(x, 3), 'y': round(y, 3)}})
    return {'status': 'HOLD' if issues else 'REVIEW_REQUIRED', 'recordCount': len(snapshot['observations']), 'issues': issues, 'gaps': gaps, 'note': 'No country, biome, ecoregion or coordinate is inferred by this tool.'}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    _, snapshot, _, _ = load_package(args.dataset)
    args.report.write_text(json.dumps(check(snapshot), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
