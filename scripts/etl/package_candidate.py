"""Yerel aday girdilerini byte düzeyinde koruyan sürümlü paket. Yayın izni vermez."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
from audit_dataset import load_package
from enrich_candidate import audit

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
    if len({x['id'] for x in s['observations']}) != len(s['observations']):
        raise ValueError('Duplicate observation ID')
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


def extend_observations(baseline_dir, enrichment_dir, parent, additions=None):
    """Use existing Story/gallery coverage and preserve original observation rows."""
    baseline_dir = Path(baseline_dir)
    enrichment_dir = Path(enrichment_dir)
    _, baseline, stories, gallery = load_package(baseline_dir)
    snapshot = json.loads((enrichment_dir/'preview.candidate.json').read_bytes())
    evidence = json.loads((enrichment_dir/'preview.evidence.json').read_bytes())
    if evidence.get('status') != 'ecoregion_candidate_not_published':
        raise ValueError('Expected the geographic enrichment evidence')
    attributions = audit(snapshot, evidence)
    regions = {row['observationId']: row for row in evidence['biomeEnrichment']['observations']}
    if set(regions) != set(attributions):
        raise ValueError('Ecoregion and attribution coverage differ')
    names = {row['id']: row['scientificName'] for row in baseline['species']}
    if additions:
        curated = json.loads(Path(additions).read_bytes())
        collected = {row['id']: row for row in snapshot['species']}
        for profile in curated['species']:
            sid = profile['id']
            if sid in names or sid not in collected or collected[sid]['scientificName'] != profile['scientificName']:
                raise ValueError('Curated taxon must match a new collected species exactly')
            if not all(profile.get(k) for k in ('commonName', 'family', 'taxonomyUrl')):
                raise ValueError('Curated species requires taxonomy and family')
            species = dict(collected[sid], **profile)
            species['sources'] = collected[sid]['sources'] + profile.get('sources', [])
            baseline['species'].append(species)
            names[sid] = species['scientificName']
        stories['items'].extend(curated['stories'])
        gallery['items'].extend(curated['gallery'])
    for row in snapshot['species']:
        if row['id'] in names and names[row['id']] != row['scientificName']:
            raise ValueError('New species require matching Story and gallery sources')
    observations = {row['id']: row for row in baseline['observations']}
    for row in snapshot['observations']:
        if row['speciesId'] not in names:
            if additions:
                continue
            raise ValueError('New species require matching Story and gallery sources')
        if row['id'] in observations:
            if row['speciesId'] != observations[row['id']]['speciesId']:
                raise ValueError('Conflicting species for an existing observation')
            continue
        note = attributions[row['id']]
        if not row['photoUrl'] or not note['photoSourceUrl']:
            continue
        if regions[row['id']]['biome'] != row['biome']:
            raise ValueError('Biome evidence does not match snapshot')
        observations[row['id']] = dict(row, observer=note['observer'], photoSourceUrl=note['photoSourceUrl'],
                                       ecoregion=regions[row['id']]['ecoregion'])
    if len(observations) == len(baseline['observations']):
        raise ValueError('No additional eligible observations')
    baseline['observations'] = list(observations.values())
    manifest = baseline['manifest']
    fingerprint = hashlib.sha256(json.dumps([baseline['species'], baseline['observations']], sort_keys=True).encode()).hexdigest()[:16]
    manifest['dataVersion'] = f'expanded-candidate-{fingerprint}'
    manifest['generatedAt'] = dt.datetime.now(dt.timezone.utc).isoformat()
    manifest['sourceVersions'].update(snapshot['manifest']['sourceVersions'])
    with tempfile.TemporaryDirectory(prefix='bloomatlas-snapshot-') as working:
        path = Path(working)/'snapshot.json'
        path.write_text(json.dumps(baseline, ensure_ascii=False) + '\n', encoding='utf-8')
        story_path, gallery_path = baseline_dir/'name-origins.json', baseline_dir/'gallery.json'
        if additions:
            story_path, gallery_path = Path(working)/'stories.json', Path(working)/'gallery.json'
            for output, content in ((story_path, stories), (gallery_path, gallery)):
                content['dataVersion'] = manifest['dataVersion']
                output.write_text(json.dumps(content, ensure_ascii=False) + '\n', encoding='utf-8')
        return pack(path, story_path, gallery_path, parent)


if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    for name in ('snapshot','stories','gallery','base-package','extend-observations'):
        p.add_argument('--'+name)
    p.add_argument('--parent', required=True)
    p.add_argument('--curated-additions', help='Private species, stories and gallery JSON for new taxa')
    a = p.parse_args()
    if a.base_package and a.extend_observations and not any((a.snapshot, a.stories, a.gallery)):
        print(extend_observations(a.base_package, a.extend_observations, a.parent, a.curated_additions))
    elif all((a.snapshot, a.stories, a.gallery)) and not (a.base_package or a.extend_observations or a.curated_additions):
        print(pack(a.snapshot, a.stories, a.gallery, a.parent))
    else:
        p.error('Supply --snapshot, --stories and --gallery or --base-package and --extend-observations')
