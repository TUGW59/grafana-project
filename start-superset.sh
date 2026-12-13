#!/usr/bin/env bash
# A fresh, isolated final Superset stack. Never remove old volumes.
set -Eeuo pipefail
umask 077
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$root"
command -v python3 >/dev/null || { echo 'Python 3 is required (Ubuntu/WSL).' >&2; exit 1; }
docker compose version >/dev/null
docker info >/dev/null
release="$root/data/release"
digest=$(python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$release/manifest.json")
state="${XDG_DATA_HOME:-$HOME/.local/share}/bloomatlas/superset-final/$digest"
mkdir -p "$state"
chmod 700 "$state"
project="bloomatlas-superset-final-${digest:0:12}"
export BLOOMATLAS_SEASONAL_CSV="$state/seasonal.csv"
export BLOOMATLAS_SUPERSET_PORT="${BLOOMATLAS_SUPERSET_PORT:-8088}"
envfile="$state/compose.env"
temp=$(mktemp -d "$state/prepare.XXXXXX")
trap 'rm -rf -- "$temp"' EXIT
python3 "$root/superset/export_analytics.py" --dataset "$release" --out "$temp/seasonal.csv"
if [ -e "$BLOOMATLAS_SEASONAL_CSV" ]; then
    cmp "$temp/seasonal.csv" "$BLOOMATLAS_SEASONAL_CSV" || { echo 'Existing aggregate differs; refusing to replace it.' >&2; exit 1; }
else
    mv "$temp/seasonal.csv" "$BLOOMATLAS_SEASONAL_CSV"
fi
# PostgreSQL reads this public, aggregate-only seed as its own container UID.
# Keep credentials and the state directory private; only the CSV needs read access.
chmod 644 "$BLOOMATLAS_SEASONAL_CSV"
python3 - "$envfile" <<'PY'
import os, secrets, sys
path = sys.argv[1]
keys = ['BLOOMATLAS_SQL_OWNER_PASSWORD', 'BLOOMATLAS_SQL_READER_PASSWORD',
        'BLOOMATLAS_SUPERSET_SECRET', 'BLOOMATLAS_SUPERSET_PASSWORD']
try:
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
except FileExistsError:
    os.chmod(path, 0o600)
    with open(path, encoding='utf-8') as f:
        existing = dict(line.rstrip('\n').split('=', 1) for line in f if line.strip())
    if set(existing) != set(keys) or not all(existing.values()):
        raise SystemExit('Invalid existing local credentials; refusing to overwrite them.')
else:
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        for key in keys:
            f.write(f'{key}={secrets.token_urlsafe(48)}\n')
PY
# Prevent inherited environment values from overriding the persistent credentials.
unset BLOOMATLAS_SQL_OWNER_PASSWORD BLOOMATLAS_SQL_READER_PASSWORD BLOOMATLAS_SUPERSET_SECRET BLOOMATLAS_SUPERSET_PASSWORD
compose=(docker compose --project-name "$project" -f "$root/superset/compose.final.yaml" --env-file "$envfile")
case "${1:-up}" in
    up)
        if ! "${compose[@]}" up -d --build; then
            "${compose[@]}" ps -a
            "${compose[@]}" logs --tail=80 analytics superset >&2
            exit 1
        fi
        ;;
    stop)
        "${compose[@]}" stop
        exit 0
        ;;
    status)
        "${compose[@]}" ps
        exit 0
        ;;
    *)
        echo 'Usage: bash start-superset.sh [up|stop|status]' >&2
        exit 2
        ;;
esac
# Readiness and SQL checks are mandatory; a running container alone is not enough.
python3 - "$BLOOMATLAS_SUPERSET_PORT" <<'PY'
import sys, time, urllib.request
url = f'http://127.0.0.1:{sys.argv[1]}/health'
for _ in range(180):
    try:
        with urllib.request.urlopen(url, timeout=3) as r:
            if r.status == 200:
                break
    except OSError:
        pass
    time.sleep(2)
else:
    raise SystemExit('Superset health check failed; inspect Compose logs.')
PY
expected=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["counts"]["observations"])' "$release/manifest.json")
expected_hash=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["files"]["bloomatlas.json"])' "$release/manifest.json")
actual=$("${compose[@]}" exec -T analytics psql -U atlas_owner -d bloomatlas -Atc 'SELECT sum(observation_count) FROM seasonal_observations')
hash=$("${compose[@]}" exec -T analytics psql -U atlas_owner -d bloomatlas -Atc 'SELECT DISTINCT snapshot_sha256 FROM seasonal_observations')
[ "$actual" = "$expected" ] && [ "$hash" = "$expected_hash" ] || { echo 'SQL snapshot mismatch' >&2; exit 1; }
chart=$("${compose[@]}" exec -T analytics psql -U atlas_owner -d superset_meta -Atc "SELECT id FROM slices WHERE slice_name='BloomAtlas Seasonal Observation Atlas' AND viz_type='bloomatlas-seasonal-atlas'")
[[ "$chart" =~ ^[0-9]+$ ]] || { echo 'Expected exactly one provisioned chart' >&2; exit 1; }
echo "Verified: $actual observations; source SHA256 matches."
echo "Open http://127.0.0.1:$BLOOMATLAS_SUPERSET_PORT/explore/?slice_id=$chart"
echo "Username: admin"
echo "Read your generated password locally: grep '^BLOOMATLAS_SUPERSET_PASSWORD=' '$envfile'"
