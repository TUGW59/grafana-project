#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")/../.."
TMP=$(mktemp -d)
PID=''
cleanup() { if [[ -n "$PID" ]]; then kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true; fi; rm -rf -- "$TMP"; }
trap cleanup EXIT
# Yalnız CI için sentetik test girdisi; public veri paketi değildir.
python3 - "$TMP" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);status='candidate_not_publication_approved';sid='synthetic-test';name='Synthetic test plant'
s={'manifest':{'mode':'verified','dataVersion':'synthetic-test-candidate'},'species':[{'id':sid,'scientificName':name,'commonName':'TEST ONLY','family':None,'sources':[]}],'observations':[]}
for i in (1,2): s['observations'].append({'id':f'test-{i}','speciesId':sid,'source':'iNaturalist','demo':False,'latitude':0,'longitude':0,'observedAt':f'2026-01-0{i}','observationMonth':1,'country':'Turkey' if i == 2 else None,'continent':'TEST','biome':'TEST','photoUrl':None,'photoLicense':None,'photoAttribution':None,'observationLicense':None,'sourceUrl':'https://example.invalid/test'})
t={'dataVersion':'synthetic-test','status':status,'items':[{'speciesId':sid,'scientificName':name,'nameOrigin':{'text':'TEST ONLY','scope':'TEST ONLY','status':'source_checked_draft','sources':[{'publisher':'Test','url':'https://example.invalid/test','accessedAt':'2026-01-01'}]}}]}
g={'dataVersion':'synthetic-test','status':status,'items':[{'speciesId':sid,'scientificName':name,'rank':i,'fileTitle':f'File:SyntheticTest{i}.jpg','filePage':f'https://commons.wikimedia.org/wiki/File:SyntheticTest{i}.jpg','previewUrl':f'https://upload.wikimedia.org/wikipedia/commons/a/ab/SyntheticTest{i}.jpg','width':900,'height':800,'artist':'Test','credit':'Test','licenseName':'CC BY 4.0','licenseUrl':'https://creativecommons.org/licenses/by/4.0','status':'metadata_shortlisted_pending_visual_review'} for i in (1,2)]}
for n,x in [('snapshot',s),('stories',t),('gallery',g)]: (p/(n+'.json')).write_text(json.dumps(x))
PY
DATA=$(python3 scripts/etl/package_candidate.py --snapshot "$TMP/snapshot.json" --stories "$TMP/stories.json" --gallery "$TMP/gallery.json" --parent "$TMP")
deno run --allow-read="$DATA" api/src/preview.ts --dataset-dir "$DATA" --check
mkdir "$TMP/missing"
if deno run --allow-read="$TMP/missing" api/src/preview.ts --dataset-dir "$TMP/missing" --check >"$TMP/missing.log" 2>&1; then echo 'Expected missing dataset rejection'; exit 1; fi
grep -q 'Required dataset file unavailable: manifest.json' "$TMP/missing.log"
deno run --allow-read="$DATA" --allow-net=0.0.0.0:8000 api/src/preview.ts --dataset-dir "$DATA" >"$TMP/server.log" 2>&1 &
PID=$!
if ! python3 scripts/etl/smoke_runtime.py --dataset "$DATA" --api-port 8000; then cat "$TMP/server.log"; exit 1; fi
python3 scripts/etl/smoke_replay.py "$DATA/bloomatlas.json" 8000
