"""Create one private Compose environment for an isolated local Superset run."""
import argparse
import os
from pathlib import Path
import secrets


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--csv', type=Path, required=True)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    csv = args.csv.resolve(strict=True)
    assets = args.assets.resolve(strict=True)
    if not csv.is_file() or not assets.is_dir():
        parser.error('Expected a CSV file and compiled assets directory')
    values = {
        'BLOOMATLAS_SEASONAL_CSV': str(csv),
        'BLOOMATLAS_SUPERSET_ASSETS': str(assets),
        'BLOOMATLAS_SQL_OWNER_PASSWORD': secrets.token_urlsafe(32),
        'BLOOMATLAS_SQL_READER_PASSWORD': secrets.token_urlsafe(32),
        'BLOOMATLAS_SUPERSET_SECRET': secrets.token_urlsafe(48),
        'BLOOMATLAS_SUPERSET_PASSWORD': secrets.token_urlsafe(32),
    }
    descriptor = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w', encoding='utf-8') as file:
        for key, value in values.items():
            file.write(f'{key}={value}\n')
    print(f'Private Compose environment created: {args.out.resolve()}')


if __name__ == '__main__':
    main()
