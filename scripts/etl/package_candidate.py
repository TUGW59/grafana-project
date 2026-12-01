"""Yerel aday girdilerini byte düzeyinde koruyan sürümlü paket. Yayın izni vermez."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

STATUS = 'candidate_not_publication_approved'


def pack(snapshot, stories, gallery, parent):
    names = ('bloomatlas.json', 'name-origins.json', 'gallery.json')
    raw = {name: Path(path).read_bytes() for name, path in zip(names, (snapshot, stories, gallery))}
    s, t, g = (json.loads(raw[name]) for name in names)
    if s['manifest']['mode'] != 'verified' or 'candidate' not in s['manifest']['dataVersion'] or not s['observations']:
        raise ValueError('Expected candidate snapshot')
    if t['status'] != STATUS or g['status'] != STATUS:
        raise ValueError('Expected candidate story/gallery')
    ids = {x['id']: x['scientificName'] for x in s['species']}
    if not ids or len(ids) != len(s['species']) or {x['speciesId']: x['scientificName'] for x in t['items']} != ids or len(t['items']) != len(ids):
        raise ValueError('Story species mismatch')
    if any(x['speciesId'] not in ids or x['source'] != 'iNaturalist' or x['demo'] is not False for x in s['observations']):
        raise ValueError('Observation identity/source mismatch')
    keys = {(x['speciesId'], x['rank']) for x in g['items']}
    if keys != {(i, rank) for i in ids for rank in (1, 2)} or len(keys) != len(g['items']) or any(ids.get(x['speciesId']) != x['scientificName'] for x in g['items']):
        raise ValueError('Gallery species/rank mismatch')
    hashes = {name: hashlib.sha256(content).hexdigest() for name, content in raw.items()}
    package_id = hashlib.sha256(''.join(hashes.values()).encode()).hexdigest()[:12]
    manifest = {'schemaVersion': 1, 'status': STATUS, 'packageVersion': '0.1.0-candidate-' + package_id, 'snapshotVersion': s['manifest']['dataVersion'], 'counts': {'species':len(ids),'observations':len(s['observations']),'stories':len(t['items']),'gallery':len(g['items'])}, 'files': hashes}
    parent = Path(parent).expanduser().resolve()
    parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Her çalıştırma yeni dizin üretir; önceki veri paketi değiştirilmez.
    out = Path(tempfile.mkdtemp(prefix='dataset-candidate-', dir=parent))
    for name, content in raw.items():
        (out/name).write_bytes(content)
        (out/name).chmod(0o600)
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    (out/'manifest.json').chmod(0o600)
    return out


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    for name in ('snapshot','stories','gallery','parent'):
        p.add_argument('--'+name, required=True)
    a = p.parse_args()
    print(pack(a.snapshot, a.stories, a.gallery, a.parent))
