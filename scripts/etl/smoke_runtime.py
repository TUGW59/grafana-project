"""API ve isteğe bağlı Grafana/Infinity smoke. Yalnız localhost, özel veri yazılmaz."""
import argparse
import base64
import json
import os
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def request(base, path, body=None, auth=None, status=200):
    headers = {'Accept': 'application/json'}
    if auth:
        headers['Authorization'] = 'Basic ' + base64.b64encode(('admin:' + auth).encode()).decode()
    if body is not None:
        headers['Content-Type'] = 'application/json'
    req = Request(base + path, data=None if body is None else json.dumps(body).encode(), headers=headers)
    try:
        with urlopen(req, timeout=90 if body is not None else 15) as response:
            require(response.status == status, 'Unexpected HTTP status: ' + path.split('?')[0])
            return response.read()
    except HTTPError as exc:
        require(exc.code == status, 'Unexpected HTTP status: ' + path.split('?')[0] + ' ' + str(exc.code))
        return exc.read()


def get(base, path, **kwargs):
    return json.loads(request(base, path, **kwargs))


def wait(base, path, auth=None, seconds=120):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        try:
            return get(base, path, auth=auth)
        except (OSError, RuntimeError, ValueError):
            time.sleep(2)
    raise RuntimeError('Service not ready: ' + base + path)


def check_rows(actual, expected, keys, label):
    def index(rows):
        return sorted(tuple(str(row.get(k)) for k in keys) for row in rows)
    require(index(actual) == index(expected), 'Data identity mismatch: ' + label)


def get_pages(base, endpoint, **filters):
    rows = []
    while True:
        params = urlencode({'limit': 200, 'offset': len(rows), **filters})
        page = get(base, f'/v1/{endpoint}?{params}')
        require(page['offset'] == len(rows) and len(page['items']) == min(200, page['total'] - len(rows)), 'Incomplete API page')
        rows.extend(page['items'])
        if len(rows) == page['total']:
            return rows


def check_observations(actual, expected):
    reference = json.loads((Path(__file__).resolve().parents[2]/'data/reference/countries.v1.json').read_text())
    aliases = {}
    def key(value):
        return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', value).strip()).lower()
    for country in reference['countries']:
        for alias in (country['iso2'], country['iso3'], country['displayNameEn'], country['displayNameTr'], *country['verifiedAliases']):
            normalized = key(alias)
            require(normalized not in aliases or aliases[normalized] == country['iso2'], 'Ambiguous country reference alias')
            aliases[normalized] = country['iso2']
    require(all('countryCode' in row for row in actual), 'Observation countryCode missing')
    original_rows = [{k: v for k, v in row.items() if k != 'countryCode'} for row in actual]
    require(sorted(original_rows, key=lambda x: x['id']) == sorted(expected, key=lambda x: x['id']), 'Observation payload mismatch')
    for row in actual:
        country = row.get('country')
        code = aliases.get(key(country)) if country else None
        require(row['countryCode'] == code, 'Observation countryCode mismatch: ' + row['id'])


def api_checks(base, dataset):
    s = json.loads((dataset/'bloomatlas.json').read_text())
    stories = json.loads((dataset/'name-origins.json').read_text())
    gallery = json.loads((dataset/'gallery.json').read_text())
    manifest = json.loads((dataset/'manifest.json').read_text())
    require(s['observations'] and s['species'], 'Expected observations and species')
    health = wait(base, '/health')
    require(health['status']=='ok' and health['dataVersion']==s['manifest']['dataVersion'], 'Health version mismatch')
    meta = get(base,'/v1/metadata')
    require(meta['counts']=={k:manifest['counts'][k] for k in ('species','observations')}, 'Metadata count mismatch')
    observations = get_pages(base, 'observations')
    species = get_pages(base, 'species')
    check_observations(observations, s['observations'])
    require(sorted(species,key=lambda x:x['id'])==sorted(s['species'],key=lambda x:x['id']), 'Species payload mismatch')
    sample = observations[0]
    filters = {k:sample[field] for k,field in [('continent','continent'),('biome','biome'),('month','observationMonth'),('speciesId','speciesId')] if sample.get(field) is not None}
    expected = [o for o in observations if all(o[{'month':'observationMonth'}.get(k,k)]==v for k,v in filters.items())]
    filtered = get_pages(base, 'observations', **filters)
    check_rows(filtered,expected,['id'],'API combined filter')
    require(get(base,'/v1/observations?month=13',status=400)['error']['code']=='INVALID_MONTH','Bad filter not rejected')
    options=get(base,'/v1/preview-options')['items']
    require(any(x['kind']=='manifest' and x['value']==s['manifest']['dataVersion'] for x in options),'Candidate marker missing')
    story_rows = get(base,'/v1/stories')
    expected_story=[dict(speciesId=i['speciesId'],scientificName=i['scientificName'],text=i['nameOrigin']['text'],scope=i['nameOrigin']['scope'],publisher=a['publisher'],sourceUrl=a['url'],accessedAt=a['accessedAt'],status=i['nameOrigin']['status'],dataVersion=stories['dataVersion']) for i in stories['items'] for a in i['nameOrigin']['sources']]
    require(story_rows['mode']==stories['status'],'Story provenance mismatch')
    keys=list(expected_story[0]);check_rows(story_rows['items'],expected_story,keys,'Story rows')
    gallery_rows=get(base,'/v1/gallery')
    require(gallery_rows['mode']==gallery['status'],'Gallery provenance mismatch')
    check_rows(gallery_rows['items'],gallery['items'],['speciesId','rank','filePage','artist','credit','licenseUrl','previewUrl'],'Gallery rows')
    for endpoint, rows in [('stories',story_rows['items']),('gallery',gallery_rows['items'])]:
        wanted=[r for r in rows if r['speciesId']==sample['speciesId']]
        require(get(base,'/v1/'+endpoint+'/'+quote(sample['speciesId'],safe=''))['items']==wanted,'Detail route mismatch: '+endpoint)
    print('[OK] Runtime API: health, metadata, exact observations/species, country codes, combined filter, error, manifest, story and gallery detail')
    return s,options,story_rows['items'],gallery_rows['items'],filters,expected


def frame_rows(response, ref):
    result=response['results'][ref]
    require(not result.get('error') and result.get('status',200)<400,'Infinity error: '+ref)
    rows=[]
    for frame in result.get('frames',[]):
        fields=[x['name'] for x in frame['schema']['fields']]
        values=frame['data']['values']
        require(len(fields)==len(values),'Infinity field/value mismatch: '+ref)
        require(len({len(v) for v in values})<=1,'Infinity column length mismatch: '+ref)
        rows.extend(dict(zip(fields,row)) for row in zip(*values))
    return rows


def grafana_checks(base, auth, api_data):
    s,options,stories,gallery,filters,filtered=api_data
    wait(base,'/api/health',auth,180)
    datasource=wait(base,'/api/datasources/uid/bloomatlas-infinity',auth,120)
    require(datasource['type']=='yesoreyeram-infinity-datasource','Wrong datasource')
    variants={k:'__all__' for k in ('continent', 'biome', 'month', 'species', 'observationId', 'flowerId')}
    def dashboard(uid,plugin):
        d=wait(base,'/api/dashboards/uid/'+uid,auth,120)['dashboard']
        panel=next(p for p in d['panels'] if p['type']==plugin)
        bundle=request(base,'/public/plugins/'+plugin+'/module.js',auth=auth)
        require(len(bundle)>10000 and not bundle.lstrip().startswith(b'<'),'Plugin bundle missing: '+plugin)
        return panel
    def query(panel,vars):
        targets=json.loads(json.dumps(panel['targets']))
        for q in targets:
            for k,v in vars.items():q['url']=q['url'].replace('${'+k+':percentencode}',quote(str(v),safe=''))
            require('${' not in q['url'],'Unresolved dashboard variable')
            q.update(intervalMs=1000,maxDataPoints=200)
        return get(base,'/api/ds/query',body={'from':'now-6h','to':'now','queries':targets},auth=auth)
    world=dashboard('bloomatlas-world-preview','tugcetopuz-bloomatlasworld-panel')
    story=dashboard('bloomatlas-story-preview','samirapordugan-bloomatlasstory-panel')
    sample = sorted(s['observations'], key=lambda row: row['id'])[-1]
    observations = sorted(s['observations'], key=lambda row: row['id'])[:200]
    species = sorted(s['species'], key=lambda row: row['id'])[:200]
    w=query(world,variants);t=query(story,{**variants,'flowerId':sample['speciesId'],'observationId':sample['id']})
    story_is_scoped = any('${observationId:percentencode}' in q['url'] for q in story['targets'])
    for resp,ref,expected,keys,label in [(w,'A',observations,['id','speciesId'],'World observations'),(w,'B',species,['id','scientificName'],'World species'),(t,'A',species,['id','scientificName'],'Story species'),(t,'B',[sample] if story_is_scoped else observations,['id','speciesId'],'Story observations'),(t,'D',stories,['speciesId','sourceUrl','text'],'Story sources'),(t,'E',gallery,['speciesId','rank','filePage','licenseUrl'],'Gallery')]:
        # Grafana may represent numeric columns as floats, normalise ranks only.
        actual=frame_rows(resp,ref)
        if 'rank' in keys:
            actual=[dict(row,rank=int(row['rank'])) for row in actual]
        check_rows(actual,expected,keys,label)
    for resp in (w,t): check_rows(frame_rows(resp,'C'),options,['kind','value'],'Preview options')
    v={**variants,**{('species' if k=='speciesId' else k):value for k,value in filters.items()}}
    check_rows(frame_rows(query(world,v),'A'),filtered[:200],['id','speciesId'],'Infinity combined filter')
    if story_is_scoped:
        focused = frame_rows(query(world, {**variants, 'observationId': sample['id']}), 'A')
        require(focused[0]['id'] == sample['id'] and focused[0]['matchingTotal'] == len(s['observations']), 'Infinity return selection or total failed')
    print('[OK] Grafana: two dashboard UIDs, two bundles, all A/B/C/D/E DataFrames, combined filter')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--dataset',type=Path,required=True);p.add_argument('--api-port',type=int,required=True);p.add_argument('--grafana-port',type=int)
    a=p.parse_args();result=api_checks('http://127.0.0.1:'+str(a.api_port),a.dataset)
    if a.grafana_port:
        grafana_checks('http://127.0.0.1:'+str(a.grafana_port),os.environ['BLOOMATLAS_ADMIN_PASSWORD'],result)
