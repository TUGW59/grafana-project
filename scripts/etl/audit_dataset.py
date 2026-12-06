"""Aday paketi yeniden denetler; kaynak verisini değiştirmez, yayın onayı vermez."""
import argparse
import collections
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import urlencode, urlsplit, unquote
from urllib.request import Request, urlopen

STATUS = 'candidate_not_publication_approved'
FILES = ('bloomatlas.json', 'name-origins.json', 'gallery.json')
LICENSE = {'CC0': 'cc0', 'CC BY': 'cc-by'}


def load_package(root):
    root = Path(root)
    manifest = json.loads((root/'manifest.json').read_bytes())
    if manifest.get('schemaVersion') != 1 or manifest.get('status') != STATUS or set(manifest.get('files', {})) != set(FILES):
        raise ValueError('Invalid candidate manifest')
    raw = [(root/n).read_bytes() for n in FILES]
    for n, b in zip(FILES, raw):
        if hashlib.sha256(b).hexdigest() != manifest['files'][n]:
            raise ValueError('SHA256 mismatch: '+n)
    s, t, g = map(json.loads, raw)
    if s['manifest']['mode'] != 'verified' or not s['manifest']['dataVersion'].strip() or t['status'] != STATUS or g['status'] != STATUS:
        raise ValueError('Not a candidate dataset')
    species = {x['id']: x['scientificName'] for x in s['species']}
    if len(species) != len(s['species']) or not species or len(t['items']) != len(species) or {x['speciesId']: x['scientificName'] for x in t['items']} != species:
        raise ValueError('Story/species mismatch')
    if len({x['id'] for x in s['observations']}) != len(s['observations']) or any(x['speciesId'] not in species or x['source'] != 'iNaturalist' or x['demo'] is not False for x in s['observations']):
        raise ValueError('Invalid observations')
    keys = {(x['speciesId'],x['rank']) for x in g['items']}
    if keys != {(i,r) for i in species for r in (1,2)} or len(keys) != len(g['items']) or any(species.get(x['speciesId']) != x['scientificName'] for x in g['items']):
        raise ValueError('Gallery/species mismatch')
    counts = dict(species=len(species),observations=len(s['observations']),stories=len(t['items']),gallery=len(g['items']))
    if manifest.get('counts') != counts or manifest.get('snapshotVersion') != s['manifest']['dataVersion']:
        raise ValueError('Manifest counts/version mismatch')
    return manifest, s, t, g


def strict_url(url, host, pattern):
    try:
        p = urlsplit(url)
        return p.scheme == 'https' and p.netloc == host and bool(re.fullmatch(pattern, p.path))
    except (ValueError, TypeError, AttributeError):
        return False


def photo_id(url):
    if not strict_url(url,'www.inaturalist.org',r'/photos/\d+'):
        return None
    return int(urlsplit(url).path.split('/')[-1])


def taxon_id(s):
    urls = [x.get('url') for x in s['sources'] if strict_url(x.get('url'),'www.inaturalist.org',r'/taxa/\d+')]
    return int(urlsplit(urls[0]).path.split('/')[-1]) if len(urls) == 1 else None


def check_observation(o, species, current):
    issues=[]
    oid = int(o['id'][5:]) if re.fullmatch(r'inat-\d+',o['id']) else None
    if oid is None or current.get('id') != oid or o.get('sourceUrl') != f'https://www.inaturalist.org/observations/{oid}':
        issues.append('observation_identity')
    if current.get('obscured') is not False or current.get('geoprivacy') not in (None,'open') or current.get('taxon_geoprivacy') not in (None,'open'):
        issues.append('location_not_open')
    if current.get('quality_grade') != 'research' or current.get('captive') is not False:
        issues.append('quality_or_captive')
    taxon = current.get('taxon') or {}
    if taxon_id(species) is None or taxon.get('id') != taxon_id(species) or taxon.get('name') != species['scientificName'] or taxon.get('is_active') is False:
        issues.append('taxonomy_changed')
    geo=current.get('geojson') or {}; point=geo.get('coordinates')
    if geo.get('type') != 'Point' or not isinstance(point,list) or len(point)!=2 or any(not isinstance(x,(float,int)) for x in point) or abs(point[0]-o['longitude'])>1e-6 or abs(point[1]-o['latitude'])>1e-6:
        issues.append('coordinates_changed_or_missing')
    if current.get('observed_on') != o.get('observedAt'):
        issues.append('date_changed')
    if not LICENSE.get(o.get('observationLicense')) or current.get('license_code') != LICENSE.get(o.get('observationLicense')):
        issues.append('observation_license_changed_or_missing')
    user=current.get('user') or {}; author=user.get('name') or user.get('login')
    if not author or author != o.get('observer'):
        issues.append('observer_credit_changed_or_missing')
    pid=photo_id(o.get('photoSourceUrl'))
    photos=[p for p in current.get('photos',[]) if pid is not None and p.get('id')==pid]
    if len(photos)!=1:
        issues.append('photo_missing'); p={}
    else:
        p=photos[0]
        pattern=rf'/photos/{pid}/(?:square|small|medium|large|original)\.(?:jpg|jpeg|png)'
        if not strict_url(o.get('photoUrl'),'inaturalist-open-data.s3.amazonaws.com',pattern) or not strict_url(p.get('url'),'inaturalist-open-data.s3.amazonaws.com',pattern):
            issues.append('photo_url_changed_or_not_open')
        if not LICENSE.get(o.get('photoLicense')) or p.get('license_code') != LICENSE.get(o.get('photoLicense')):
            issues.append('photo_license_changed_or_missing')
        if not p.get('attribution') or p['attribution']!=o.get('photoAttribution'):
            issues.append('photo_credit_changed_or_missing')
    # v1 kodları lisansın sürümünü kanıtlamaz; ayrı kaynak sayfası incelemesi gerekir.
    return dict(id=o['id'],speciesId=o['speciesId'],status='hold' if issues else 'metadata_match',issues=issues,
                observationLicenseCode=current.get('license_code'),photoLicenseCode=p.get('license_code'),
                exactLicenseVersions='manual_review_required')


def plain(value):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',str(value or ''))).split())


def license_url(value):
    p=urlsplit(str(value or ''))
    if p.scheme not in ('http','https') or p.netloc != 'creativecommons.org' or p.query or p.fragment:
        return ''
    if p.path in ('/publicdomain/zero/1.0', '/publicdomain/zero/1.0/', '/publicdomain/zero/1.0/deed.en', '/publicdomain/zero/1.0/deed.en/'):
        return 'https://creativecommons.org/publicdomain/zero/1.0'
    if not re.fullmatch(r'/licenses/by(?:-sa)?/(?:2\.0|2\.5|3\.0|4\.0)/?',p.path):
        return ''
    return 'https://creativecommons.org'+p.path.rstrip('/')


def check_gallery(g,page):
    issues=[]
    info=(page.get('imageinfo') or [{}])[0]; meta=info.get('extmetadata') or {}
    def val(k): return (meta.get(k) or {}).get('value','')
    if page.get('missing') is True or page.get('title') != g['fileTitle']:
        issues.append('file_missing_or_title_changed')
    source_license_name = plain(val('LicenseShortName'))
    if source_license_name == 'CC0' and license_url(val('LicenseUrl')) == 'https://creativecommons.org/publicdomain/zero/1.0':
        source_license_name = 'CC0 1.0'
    if not license_url(g.get('licenseUrl')) or license_url(val('LicenseUrl')) != license_url(g.get('licenseUrl')) or source_license_name != g['licenseName']:
        issues.append('license_changed_or_missing')
    if not plain(val('Artist')) or plain(val('Artist')) != plain(g.get('artist')) or plain(val('Credit')) != plain(g.get('credit')):
        issues.append('credit_changed_or_missing')
    if info.get('width') != g['width'] or info.get('height') != g['height']:
        issues.append('dimensions_changed_or_missing')
    # Yeni dosya sürümü veya farklı preview URL'si kesin aynı görsel diye kabul edilmez.
    old=urlsplit(g['previewUrl']); new_urls=[info.get('url'),info.get('thumburl')]
    if not any(strict_url(g.get('previewUrl'), host, r'/wikipedia/commons/.+') for host in ('upload.wikimedia.org','thumb.wikimedia.org')) or not any(u and urlsplit(u).netloc==old.netloc and unquote(urlsplit(u).path)==unquote(old.path) for u in new_urls):
        issues.append('preview_url_needs_review')
    return dict(speciesId=g['speciesId'],rank=g['rank'],fileTitle=g['fileTitle'],status='hold' if issues else 'metadata_match',issues=issues,licenseUrl=license_url(val('LicenseUrl')) or None,visualReview='pending')


class Client:
    def __init__(self): self.last=0.0
    def get(self,url,params=None):
        if params: url += '?'+urlencode(params)
        for attempt in range(2):
            time.sleep(max(0,1.1-(time.monotonic()-self.last)))
            self.last=time.monotonic()
            try:
                req=Request(url,headers={'User-Agent':'BloomAtlas university project metadata audit/1.0 (https://github.com/TUGW59/grafana-project)','Accept':'application/json'})
                with urlopen(req,timeout=18) as r:
                    data=json.loads(r.read(12_000_000))
                if 'error' in data: raise ValueError('API error')
                return data
            except Exception:
                if attempt==0: time.sleep(2)
                else: raise


def run_audit(snapshot, gallery, client):
    species={s['id']:s for s in snapshot['species']}; observations=[]; refs=[]; failures=0
    for start in range(0, len(snapshot['observations']), 25):
        batch = snapshot['observations'][start:start + 25]
        ids = [o['id'][5:] for o in batch if re.fullmatch(r'inat-\d+', o['id'])]
        current = {}
        failure = 'missing_observation'
        try:
            if failures >= 3: raise RuntimeError('network circuit open')
            if ids:
                res = client.get('https://api.inaturalist.org/v1/observations/' + ','.join(ids)).get('results', [])
                current = {f'inat-{row["id"]}': row for row in res}
                if len(current) != len(res):
                    current = {}
                    raise ValueError('duplicate observation response')
                failures = 0
        except Exception as exc:
            failures += 1
            failure = 'request_or_response_' + type(exc).__name__
        for o in batch:
            try:
                row = current.get(o['id'])
                if row is None:
                    r = dict(id=o['id'], speciesId=o['speciesId'], status='hold', issues=[failure],
                             exactLicenseVersions='manual_review_required')
                else:
                    r = check_observation(o, species[o['speciesId']], row)
            except (AttributeError, KeyError, TypeError, ValueError):
                r = dict(id=o['id'], speciesId=o['speciesId'], status='hold', issues=['invalid_observation_response'],
                         exactLicenseVersions='manual_review_required')
            observations.append(r)
        print('iNaturalist', len(observations), '/', len(snapshot['observations']), flush=True)
    for start in range(0,len(gallery['items']),8):
        batch=gallery['items'][start:start+8]
        try:
            res=client.get('https://commons.wikimedia.org/w/api.php',dict(action='query',format='json',formatversion=2,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1000,titles='|'.join(x['fileTitle'] for x in batch)))
            pages={p['title']:p for p in res['query']['pages']}
        except Exception: pages={}
        for g in batch:
            try: r=check_gallery(g,pages[g['fileTitle']])
            except Exception as exc: r=dict(speciesId=g['speciesId'],rank=g['rank'],fileTitle=g['fileTitle'],status='hold',issues=['request_or_response_'+type(exc).__name__],visualReview='pending')
            refs.append(r)
        print('Commons',len(refs),'/',len(gallery['items']),flush=True)
    return observations,refs


def generate_reports(out,manifest,s,t,g,obs,refs,reused=None):
    def count(rows): return dict(collections.Counter(x['status'] for x in rows))
    gaps=[dict(id=o['id'],speciesId=o['speciesId'],fields=[k for k in ('country','continent','biome','ecoregion') if not o.get(k)]) for o in s['observations'] if any(not o.get(k) for k in ('country','continent','biome','ecoregion'))]
    summary=dict(status='HOLD_not_publication_approved',checkedAt=dt.datetime.now(dt.timezone.utc).isoformat(),packageVersion=manifest['packageVersion'],inputHashes=manifest['files'],counts=manifest['counts'],observationChecks=count(obs),galleryChecks=count(refs),observationIssues=dict(collections.Counter(x for r in obs for x in r['issues'])),galleryIssues=dict(collections.Counter(x for r in refs for x in r['issues'])),geographyMissing={k:sum(not o.get(k) for o in s['observations']) for k in ('country','continent','biome','ecoregion')},geographyGapSpecies=dict(collections.Counter(x['speciesId'] for x in gaps)),storySourceCount=sum(len(x['nameOrigin']['sources']) for x in t['items']),exactObservationAndPhotoLicenseVersionsPending=2*len(obs),galleryVisualReviewPending=len(refs),storyContentReviewPending=len(t['items']))
    if reused:
        summary['reusedMetadata'] = reused
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (out/'audit.private.json').write_text(json.dumps(dict(summary=summary,observations=obs,gallery=refs,geographyGaps=gaps),ensure_ascii=False,indent=2)+'\n')
    # Yalnız yerel aday atıf listesi. Lisans onaylanmadan dağıtılmaz.
    lines=['# BloomAtlas attribution — DRAFT / HOLD','',f'Package: {manifest["packageVersion"]}', 'Not publication approval. Observation and photo license versions must be confirmed separately.','', '## Data providers','']
    lines.extend(f'- {k}: {v}' for k,v in s['manifest']['sourceVersions'].items())
    lines+=['- Natural Earth: public domain — https://www.naturalearthdata.com/about/terms-of-use/','- RESOLVE: Dinerstein et al. (2017), https://doi.org/10.1093/biosci/bix014','- Kew POWO: source citations per taxon; reuse review pending.','','## Observation / photo credits','']
    for o,r in zip(s['observations'],obs): lines.append(f'- {o["id"]} | {o.get("observer")} | {o.get("observationLicense")} (version pending) | {o.get("sourceUrl")} | Photo: {o.get("photoAttribution")} | {o.get("photoLicense")} (version pending) | {o.get("photoSourceUrl")} | {r["status"]}')
    lines+=['','## Reference photo credits','']
    for x,r in zip(g['items'],refs): lines.append(f'- {x["scientificName"]}: {x["fileTitle"]} | {x["artist"]} | {x["credit"]} | {x["licenseName"]} | {x["licenseUrl"]} | {x["filePage"]} | {r["status"]}; visual review pending')
    lines+=['','## Name origin sources','']
    for x in t['items']:
        for q in x['nameOrigin']['sources']: lines.append(f'- {x["scientificName"]} | {q["publisher"]} | {q["url"]} | accessed {q["accessedAt"]}')
    (out/'ATTRIBUTION.draft.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return summary


def main():
    os.umask(0o077)
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--baseline', type=Path)
    p.add_argument('--baseline-audit', type=Path)
    a=p.parse_args()
    m,s,t,g=load_package(a.dataset)
    if bool(a.baseline) != bool(a.baseline_audit):
        p.error('--baseline and --baseline-audit must be supplied together')
    old_obs, old_gallery, reused = {}, {}, None
    if a.baseline:
        old_manifest, old_snapshot, _, old_refs = load_package(a.baseline)
        report = json.loads(a.baseline_audit.read_bytes())
        summary = report['summary']
        if (summary['inputHashes'] != old_manifest['files'] or summary['packageVersion'] != old_manifest['packageVersion']
                or summary['counts'] != old_manifest['counts']):
            raise ValueError('Baseline audit does not match the baseline package')
        old_species = {row['id']: row for row in old_snapshot['species']}
        current_species = {row['id']: row for row in s['species']}
        observations = {row['id']: row for row in old_snapshot['observations']}
        gallery_rows = {row['filePage']: row for row in old_refs['items']}
        observations_audit = {row['id']: row for row in report['observations'] if row['status'] == 'metadata_match' and not row['issues']}
        gallery_audit = {(row['speciesId'], row['rank'], row['fileTitle']): row for row in report['gallery']
                         if row['status'] == 'metadata_match' and not row['issues']}
        old_obs = {row['id']: observations_audit[row['id']] for row in s['observations']
                   if observations.get(row['id']) == row and row['id'] in observations_audit
                   and old_species.get(row['speciesId']) == current_species[row['speciesId']]
                   and observations_audit[row['id']]['speciesId'] == row['speciesId']}
        for row in g['items']:
            key = (row['speciesId'], row['rank'], row['fileTitle'])
            if gallery_rows.get(row['filePage']) == row and key in gallery_audit:
                old_gallery[row['fileTitle']] = gallery_audit[key]
        print(f'Reusing metadata checks for {len(old_obs)} observations and {len(old_gallery)} gallery files checked {summary["checkedAt"]}')
        reused = dict(packageVersion=old_manifest['packageVersion'], checkedAt=summary['checkedAt'],
                      observations=len(old_obs), gallery=len(old_gallery))
    a.out.mkdir(mode=0o700,parents=False,exist_ok=False)
    obs,refs=run_audit(dict(s, observations=[row for row in s['observations'] if row['id'] not in old_obs]),
                       dict(g, items=[row for row in g['items'] if row['fileTitle'] not in old_gallery]), Client())
    observations_by_id = {**old_obs, **{row['id']: row for row in obs}}
    gallery_by_title = {**old_gallery, **{row['fileTitle']: row for row in refs}}
    obs = [observations_by_id[row['id']] for row in s['observations']]
    refs = [gallery_by_title[row['fileTitle']] for row in g['items']]
    generate_reports(a.out,m,s,t,g,obs,refs,reused)

if __name__=='__main__': main()
