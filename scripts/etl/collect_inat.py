#!/usr/bin/env python3
"""BloomAtlas: küçük, kaynaklı iNaturalist aday koleksiyonu (çevrimdışı ETL girdisi)."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import pathlib
import time
import urllib.parse
import urllib.request
import urllib.error

LICENSES = {'cc0': 'CC0', 'cc-by': 'CC BY'}
BASE = 'https://api.inaturalist.org/v1'
MONTH_GROUPS = ('1,2,3', '4,5,6', '7,8,9', '10,11,12')

# Kısıtlı istek sıklığı; ham API yanıtları veya gizli koordinatlar diske yazılmaz.
def request(path, params):
    url = BASE + path + '?' + urllib.parse.urlencode(params)
    for attempt in range(3):
        time.sleep(1.1)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'BloomAtlas-Student-Project/0.1', 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=35) as response:
                return json.load(response)['results']
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            retry_after = exc.headers.get('Retry-After', '')
            time.sleep(max(15 * (attempt + 1), min(60, int(retry_after)) if retry_after.isdecimal() else 0))
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def normalize(raw, taxon_id, species_id):
    # Yalnız açık koordinatlı, araştırma dereceli, tam tür eşleşmeli kayıtlar.
    if raw.get('quality_grade') != 'research' or raw.get('captive') is not False:
        return None
    if raw.get('obscured') is not False or raw.get('geoprivacy') not in (None, 'open') or raw.get('taxon_geoprivacy') not in (None, 'open'):
        return None
    if (raw.get('taxon') or {}).get('id') != taxon_id:
        return None
    license_name = LICENSES.get(raw.get('license_code'))
    user = raw.get('user') or {}
    author = user.get('name') or user.get('login')
    if not license_name or not isinstance(author, str) or not author.strip():
        return None
    obs_id = raw.get('id')
    if type(obs_id) is not int or obs_id <= 0:
        return None
    geo = raw.get('geojson') or {}
    coords = geo.get('coordinates')
    if geo.get('type') != 'Point' or not isinstance(coords, list) or len(coords) != 2:
        return None
    lon, lat = coords
    if not all(type(n) in (int, float) and math.isfinite(n) for n in coords) or not (-180 <= lon <= 180 and -90 <= lat <= 90):
        return None
    try:
        date = dt.date.fromisoformat(raw.get('observed_on') or '')
    except (ValueError, TypeError):
        return None
    # Fotoğraf lisansı, gözlem lisansından bağımsız olarak denetlenir.
    photo = None
    for p in raw.get('photos') or []:
        u = p.get('url') or ''
        parsed = urllib.parse.urlparse(u)
        if LICENSES.get(p.get('license_code')) and p.get('attribution') and parsed.scheme == 'https' and parsed.netloc == 'inaturalist-open-data.s3.amazonaws.com' and p.get('id'):
            photo = p
            break
    url = f'https://www.inaturalist.org/observations/{obs_id}'
    record = dict(id=f'inat-{obs_id}', speciesId=species_id, source='iNaturalist', demo=False,
                  latitude=lat, longitude=lon, observedAt=date.isoformat(), observationMonth=date.month,
                  country=None, continent=None, biome=None,
                  photoUrl=photo['url'] if photo else None,
                  photoLicense=LICENSES[photo['license_code']] if photo else None,
                  photoAttribution=photo['attribution'] if photo else None,
                  observationLicense=license_name, sourceUrl=url)
    # Atıf ve lisans bağlantıları ayrı kaynak kaydında tutulur; UI entegrasyonunda gösterilecek.
    evidence = dict(observationId=record['id'], observer=author, sourceUrl=url,
                    observationLicense=license_name, observationLicenseCode=raw['license_code'],
                    photoId=photo['id'] if photo else None,
                    photoSourceUrl=f'https://www.inaturalist.org/photos/{photo["id"]}' if photo else None,
                    photoLicenseCode=photo['license_code'] if photo else None,
                    photoAttribution=photo['attribution'] if photo else None)
    return record, evidence


def stratified_pairs(pairs, count):
    """Round-robin across observed months and coarse geographic cells."""
    strata = {}
    ranked = sorted(pairs, key=lambda pair: (pair[0]['photoUrl'] is not None, pair[0]['observedAt'], pair[0]['id']), reverse=True)
    for pair in ranked:
        row = pair[0]
        key = (row['observationMonth'], math.floor(row['latitude'] / 15), math.floor(row['longitude'] / 15))
        strata.setdefault(key, []).append(pair)
    selected = []
    for depth in range(count):
        # Keep records with separately licensed photos ahead of photo-less fallbacks.
        layer = [rows[depth] for rows in strata.values() if len(rows) > depth]
        selected.extend(layer[:count - len(selected)])
        if len(selected) == count or not layer:
            break
    return selected


def observation_query(taxon_id, months, place_id=None):
    params = {'taxon_id': taxon_id, 'quality_grade': 'research', 'captive': 'false',
              'geo': 'true', 'license': 'cc0,cc-by', 'month': months, 'per_page': 30,
              'order_by': 'id', 'order': 'desc'}
    if place_id is not None:
        params['place_id'] = place_id
    return params


def taxon_matches_seed(seed, taxon):
    name = seed.get('inatName', seed['scientificName'])
    rank = seed.get('inatRank', 'species')
    fixed_id = seed.get('inatTaxonId')
    if fixed_id is not None:
        # Different Kew/iNaturalist spelling is an explicit, reviewable mapping only.
        if type(fixed_id) is not int or fixed_id < 1 or rank != 'subspecies' or not seed.get('kewUrl', '').startswith('https://powo.science.kew.org/taxon/') or seed.get('taxonomyReviewStatus') != 'candidate_manual_equivalence_review':
            return False
    return (taxon.get('name') == name and taxon.get('rank') == rank and taxon.get('is_active') is True
            and (fixed_id is None or taxon.get('id') == fixed_id))


def collect(seed, count, cache=None, place_id=None):
    species, observations, evidence, report = [], [], [], []
    seen = set()
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    for s in seed['species']:
        # Eş adları otomatik kabul etmiyoruz; kesin tür adı bulunmazsa manuel inceleme.
        try:
            fixed_id = s.get('inatTaxonId')
            taxa = request(f'/taxa/{fixed_id}', {}) if type(fixed_id) is int and fixed_id > 0 else request('/taxa', {'q': s['scientificName'], 'rank': 'species', 'is_active': 'true', 'per_page': 30})
            matches = [t for t in taxa if taxon_matches_seed(s, t)]
            if len(matches) != 1:
                report.append({'speciesId': s['id'], 'status': 'manual_taxonomy_review', 'matches': len(matches)})
                continue
            t = matches[0]
            valid = {}
            raw_count = 0
            for months in MONTH_GROUPS:
                cache_id = hashlib.sha256(json.dumps(['inat-v1-strata-2', t['id'], s['id'], months, place_id]).encode()).hexdigest()
                checkpoint = cache / f'{cache_id}.json' if cache else None
                if checkpoint and checkpoint.exists():
                    batch = json.loads(checkpoint.read_text())
                else:
                    raw = request('/observations', observation_query(t['id'], months, place_id))
                    batch = {'count': len(raw), 'eligible': [
                        pair for item in raw if (pair := normalize(item, t['id'], s['id'])) is not None
                    ]}
                    if checkpoint:
                        temporary = checkpoint.with_suffix('.tmp')
                        temporary.write_text(json.dumps(batch))
                        temporary.replace(checkpoint)
                raw_count += batch['count']
                for pair in batch['eligible']:
                    if pair[0]['id'] not in seen:
                        valid.setdefault(pair[0]['id'], pair)
            selected = stratified_pairs(valid.values(), count)
            seen.update(pair[0]['id'] for pair in selected)
            if selected:
                sources = [dict(name='iNaturalist taxon', url=f'https://www.inaturalist.org/taxa/{t["id"]}', license=None, accessedAt=now)]
                if s.get('kewUrl'):
                    sources.append(dict(name='Kew POWO taxonomy candidate', url=s['kewUrl'], license=None, accessedAt=now))
                species.append(dict(id=s['id'], scientificName=s['scientificName'], commonName=s.get('commonName'), family=None,
                                    sources=sources))
                observations.extend(p[0] for p in selected)
                evidence.extend(p[1] for p in selected)
            report.append({'speciesId': s['id'], 'taxonId': t['id'], 'taxonMappingReview': s.get('taxonomyReviewStatus'), 'status': 'collected' if selected else 'no_eligible_observations', 'candidates': raw_count, 'accepted': len(selected)})
            print(s['id'], len(selected), 'aday gözlem', flush=True)
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError) as exc:
            report.append({'speciesId': s['id'], 'status': 'request_failed', 'reason': type(exc).__name__})
            print(s['id'], 'istek başarısız:', type(exc).__name__, flush=True)
    version = hashlib.sha256(json.dumps(observations, sort_keys=True).encode()).hexdigest()[:12]
    snapshot = dict(manifest=dict(dataVersion=f'inat-candidate-{version}', mode='verified', generatedAt=now,
                                  sourceVersions={'iNaturalist': 'API v1; collected '+now}), species=species, observations=observations)
    return snapshot, {'status':'candidate_not_published', 'accessedAt':now, 'requestedSpecies':len(seed['species']), 'placeId':place_id,
                      'placeSourceUrl':f'https://www.inaturalist.org/places/{place_id}' if place_id else None,
                      'species':report, 'attributions':evidence,
                      'limitations':['Taxonomy not yet cross-checked against WCVP', 'No country/continent/biome enrichment', 'Observation month is not flowering evidence', 'Sample is not representative', 'Review exact license versions and attribution before publishing']}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=pathlib.Path, required=True)
    p.add_argument('--out', type=pathlib.Path, required=True)
    p.add_argument('--per-species', type=int, choices=range(1, 16), default=12)
    p.add_argument('--cache', type=pathlib.Path, help='Private normalized observation checkpoints for resume')
    p.add_argument('--place-id', type=int, help='Exact iNaturalist place ID; keep distinct from taxon range')
    args = p.parse_args()
    if args.place_id is not None and args.place_id < 1:
        p.error('place ID must be positive')
    seed = json.loads(args.seed.read_text())
    if not 1 <= len(seed['species']) <= 40 or len({s['id'] for s in seed['species']}) != len(seed['species']):
        p.error('Provide 1–40 species with distinct canonical IDs')
    os.umask(0o077)
    if args.cache:
        args.cache.mkdir(parents=True, exist_ok=True)
        if args.cache.stat().st_mode & 0o077:
            p.error('The checkpoint directory must be private')
    args.out.mkdir(parents=True, exist_ok=False)
    snapshot, report = collect(seed, args.per_species, args.cache, args.place_id)
    (args.out/'inat.candidate.json').write_text(json.dumps(snapshot, ensure_ascii=False, indent=2)+'\n')
    (args.out/'inat.evidence.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(f"TOPLAM: {len(snapshot['species'])} tür, {len(snapshot['observations'])} aday gözlem")
    if not snapshot['observations']:
        raise SystemExit('Hiç uygun kayıt bulunmadı; raporu kontrol edin.')

if __name__ == '__main__':
    main()
