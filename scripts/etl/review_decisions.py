"""Local-only hash-bound review records. Structural checks are not rights proof."""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit, unquote

from audit_dataset import load_package, photo_id

DECISIONS = {'PENDING', 'ACCEPT', 'HOLD', 'REJECT'}
CATEGORIES = {'observation_license', 'photo_license', 'gallery_rights', 'name_origin'}
FIELDS = ('category', 'recordKey', 'speciesId', 'sourceUrl', 'checkedAt', 'exactLicenseName', 'licenseUrl', 'creatorCredit', 'changesMade', 'evidenceNote', 'reviewer', 'decision')
REQUIRED_FIELDS = set(FIELDS)
PLACEHOLDERS = {'placeholder','todo','tbd','unknown','n/a','none','pending','test','-','?'}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def is_https(value: object) -> bool:
    if not isinstance(value, str) or any(c.isspace() or ord(c)<32 for c in value):
        return False
    try:
        p = urlsplit(value)
        return p.scheme == 'https' and bool(p.hostname) and not p.username and not p.password and p.port in (None,443)
    except ValueError:
        return False


def is_iso_timestamp(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)', value):
        return False
    try:
        t=dt.datetime.fromisoformat(value.replace('Z','+00:00'))
        return t <= dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=5)
    except ValueError:
        return False


def meaningful(value):
    return isinstance(value,str) and bool(value.strip()) and value.strip().casefold() not in PLACEHOLDERS


def license_pair(name, url):
    """Conservative allowlist, exact version and canonical URL. No guessed version."""
    if not isinstance(name,str) or not is_https(url):
        return None
    p=urlsplit(url)
    if p.netloc != 'creativecommons.org' or p.query or p.fragment:
        return None
    path=p.path.rstrip('/')
    if path == '/publicdomain/zero/1.0' and name in ('CC0 1.0','CC0 1.0 Universal'):
        return ('CC0','1.0')
    m=re.fullmatch(r'/licenses/(by|by-sa)/(1\.0|2\.0|2\.5|3\.0|4\.0)',path)
    if m and name == 'CC '+m[1].upper()+' '+m[2]:
        return ('CC '+m[1].upper(),m[2])
    return None


def package_binding(dataset: Path) -> dict:
    manifest, snapshot, stories, gallery = load_package(dataset)
    return {'manifestSHA256': sha256_bytes((Path(dataset)/'manifest.json').read_bytes()), 'packageVersion': manifest['packageVersion'], 'snapshotVersion': manifest['snapshotVersion'], 'payloadSHA256': manifest['files'], 'snapshot':snapshot, 'stories':stories,'gallery':gallery}


def record_details(binding):
    rows={}
    def add(key,category,species,urls,license_name='',license_url='',credit='',detail=''):
        if key in rows or not urls or any(not is_https(u) for u in urls):
            raise ValueError('invalid or duplicate inventory source')
        rows[key]={'category':category,'speciesId':species,'urls':urls,'storedLicense':license_name,'storedLicenseUrl':license_url,'storedCredit':credit,'detail':detail}
    for o in binding['snapshot']['observations']:
        oid=o['id']; sp=o['speciesId']; pid=photo_id(o.get('photoSourceUrl'))
        if not re.fullmatch(r'inat-\d+',oid) or o.get('sourceUrl') != 'https://www.inaturalist.org/observations/'+oid[5:] or pid is None or o.get('photoSourceUrl')!=f'https://www.inaturalist.org/photos/{pid}':
            raise ValueError('observation/photo identity mismatch')
        add('observation:'+oid,'observation_license',sp,[o['sourceUrl']],o.get('observationLicense'),'',o.get('observer'),'Check exact observation licence, attribution and open privacy status separately from photo.')
        add(f'photo:{oid}:{pid}','photo_license',sp,[o['photoSourceUrl']],o.get('photoLicense'),'',o.get('photoAttribution'),'Check exact photo licence, attribution and relevance.')
    for g in binding['gallery']['items']:
        url=g['filePage']; p=urlsplit(url)
        if p.netloc!='commons.wikimedia.org' or p.query or p.fragment or unquote(p.path).replace('_',' ') != '/wiki/'+g['fileTitle'].replace('_',' '):
            raise ValueError('gallery source identity mismatch')
        add(f"gallery:{g['speciesId']}:{g['rank']}",'gallery_rights',g['speciesId'],[url],g['licenseName'],g['licenseUrl'],g['artist'],'Verify this file depicts the correct species, licence, artist and required credit: '+str(g.get('credit','')))
    for s in binding['stories']['items']:
        n=s['nameOrigin']; urls=[q['url'] for q in n['sources']]
        add('name-origin:'+s['speciesId'],'name_origin',s['speciesId'],urls,detail='Verify every source and independent wording, not a claim that source text is CC licensed. Text: '+n['text']+' | Scope: '+n['scope'])
    return rows


def required_records(binding):
    return {k:(v['category'],v['speciesId']) for k,v in record_details(binding).items()}


def pending_ledger(binding):
    rows=[]
    for key,d in record_details(binding).items():
        rows.append(dict(category=d['category'],recordKey=key,speciesId=d['speciesId'],sourceUrl=d['urls'][0],checkedAt='',exactLicenseName='',licenseUrl='',creatorCredit='',changesMade='',evidenceNote='',reviewer='',decision='PENDING'))
    return {'schemaVersion':1,**{k:binding[k] for k in ('packageVersion','snapshotVersion','manifestSHA256','payloadSHA256')},'decisions':rows}


def validate_ledger(ledger, binding):
    errors=[]; status=collections.Counter(); categories=collections.Counter()
    def result(required=0,provided=0):
        return {'valid':not errors,'errors':errors,'summary':{'required':required,'provided':provided,'byDecision':dict(status),'byCategory':dict(categories)}}
    if not isinstance(ledger,dict):
        errors.append('ledger must be an object'); return result()
    if type(ledger.get('schemaVersion')) is not int or ledger['schemaVersion']!=1:
        errors.append('unsupported schemaVersion')
    for field in ('packageVersion','snapshotVersion','manifestSHA256','payloadSHA256'):
        if ledger.get(field)!=binding[field]: errors.append(field+' binding mismatch')
    expected=record_details(binding); rows=ledger.get('decisions'); seen=set()
    if not isinstance(rows,list):
        errors.append('decisions must be an array'); return result(len(expected))
    for i,row in enumerate(rows):
        if not isinstance(row,dict) or set(row)!=REQUIRED_FIELDS or any(not isinstance(v,str) for v in row.values()):
            errors.append('invalid row fields or types'); continue
        key=row['recordKey']; category=row['category']; state=row['decision']; d=expected.get(key)
        if key in seen: errors.append('duplicate recordKey')
        seen.add(key)
        if d is None:
            errors.append('unknown recordKey'); continue
        if (category,row['speciesId'])!=(d['category'],d['speciesId']): errors.append('wrong category/species')
        if row['sourceUrl'] not in d['urls'] or not is_https(row['sourceUrl']): errors.append('source identity mismatch or non-HTTPS URL')
        if state not in DECISIONS: errors.append('unknown decision'); continue
        if row['checkedAt'] and not is_iso_timestamp(row['checkedAt']): errors.append('invalid checkedAt')
        if state=='ACCEPT':
            if not is_iso_timestamp(row['checkedAt']): errors.append('ACCEPT without valid checkedAt')
            for field in ('evidenceNote','reviewer'):
                if not meaningful(row[field]): errors.append('ACCEPT without meaningful '+field)
            if not row['changesMade'].strip(): errors.append('ACCEPT without changesMade declaration')
            if category=='name_origin':
                if row['exactLicenseName']!='OWN_SUMMARY' or row['licenseUrl'] or not meaningful(row['creatorCredit']): errors.append('name-origin requires OWN_SUMMARY declaration, not assumed source licence')
                if not all(u in row['evidenceNote'] for u in d['urls']): errors.append('name-origin evidence must reference every source')
            else:
                lp=license_pair(row['exactLicenseName'],row['licenseUrl'])
                if lp is None: errors.append('ACCEPT without canonical HTTPS licence/version')
                elif category=='gallery_rights':
                    if lp!=license_pair(d['storedLicense'],d['storedLicenseUrl']): errors.append('gallery licence mismatch')
                elif lp[0]!=d['storedLicense']: errors.append('observation/photo licence family mismatch')
                if not meaningful(row['creatorCredit']) or row['creatorCredit'].strip()!=str(d['storedCredit'] or '').strip(): errors.append('creator credit mismatch')
        status[state]+=1; categories[category]+=1
    if set(expected)-seen: errors.append('missing required review decisions')
    return result(len(expected),len(rows))


def safe_csv_cell(value):
    s=str(value or '')
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) or s.startswith(('\t','\r','\n')) else s


def read_queue(path):
    with Path(path).open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=list(FIELDS): raise ValueError('queue CSV headers must exactly match the review schema')
        rows=list(reader)
    if not rows or any(set(row)!=REQUIRED_FIELDS or not all(isinstance(v,str) for v in row.values()) for row in rows): raise ValueError('invalid queue rows')
    # Do not mutate evidence during import; CSV escaping is export-only.
    return rows


def private_json(path, value):
    # Exclusive creation: never overwrite any input or existing report.
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8') as f:
        json.dump(value,f,indent=2,ensure_ascii=False); f.write('\n')


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--dataset',type=Path,required=True);p.add_argument('--ledger',type=Path,required=True);p.add_argument('--summary-out',type=Path,required=True); a=p.parse_args()
    result=validate_ledger(json.loads(a.ledger.read_text()),package_binding(a.dataset))
    ready=result['valid'] and result['summary']['byDecision'].get('ACCEPT',0)==result['summary']['required']
    private_json(a.summary_out,{'status':'STRUCTURE_PASS_REVIEW_COMPLETE' if ready else 'HOLD','summary':result['summary'],'errorCategories':sorted(set(result['errors'])),'publicationApproved':False})
    if not ready: raise SystemExit('HOLD: review incomplete or invalid; inspect local summary')

if __name__=='__main__': main()
