"""Prepare an offline private review queue using the previous matching metadata audit."""
import argparse
import collections
import csv
import html
import json
import os
import tempfile
from pathlib import Path
from check_geography import check
from review_decisions import FIELDS, package_binding, record_details, pending_ledger, validate_ledger, safe_csv_cell, private_json, read_queue, license_pair, sha256_bytes, meaningful


def prior_audit(binding,audit):
    s=audit['summary']; obs=binding['snapshot']['observations']; gal=binding['gallery']['items']; counts=dict(species=len(binding['snapshot']['species']),observations=len(obs),stories=len(binding['stories']['items']),gallery=len(gal))
    if s['packageVersion']!=binding['packageVersion'] or s['inputHashes']!=binding['payloadSHA256'] or s['counts']!=counts: raise ValueError('Prior audit package binding mismatch')
    oa={o['id']:o for o in audit['observations']}; ga={(g['speciesId'],g['rank']):g for g in audit['gallery']}
    if len(oa)!=len(audit['observations']) or set(oa)!={o['id'] for o in obs} or any(oa[o['id']]['speciesId']!=o['speciesId'] for o in obs): raise ValueError('Prior observation audit identity mismatch')
    if len(ga)!=len(audit['gallery']) or set(ga)!={(g['speciesId'],g['rank']) for g in gal} or any(ga[(g['speciesId'],g['rank'])]['fileTitle']!=g['fileTitle'] for g in gal): raise ValueError('Prior gallery audit identity mismatch')
    return oa,ga


def review_groups(binding, audit_bytes):
    observations, gallery = prior_audit(binding, json.loads(audit_bytes))
    grouped = collections.defaultdict(list)
    for key, row in record_details(binding).items():
        category = row['category']
        if category == 'name_origin' or not meaningful(row['storedCredit']) or not row['storedLicense']:
            continue
        parts = key.split(':')
        evidence = gallery[(parts[1], int(parts[2]))] if category == 'gallery_rights' else observations[parts[1]]
        if evidence['status'] == 'metadata_match' and not evidence.get('issues'):
            group = (row['speciesId'], category, row['storedLicense'], row['storedLicenseUrl'])
            grouped[group].append(key)
    return {
        sha256_bytes(json.dumps([binding['manifestSHA256'], sha256_bytes(audit_bytes), group, sorted(keys)]).encode())[:24]:
        {'title': ' · '.join(filter(None, group)), 'keys': sorted(keys)}
        for group, keys in sorted(grouped.items())
    }


def apply_group(dataset, audit, ledger_path, out, group_id, reviewed):
    binding = package_binding(dataset)
    audit_bytes = audit.read_bytes()
    group = review_groups(binding, audit_bytes).get(group_id)
    if not group or dataset.resolve() in out.resolve().parents:
        raise ValueError('Unknown evidence group or output inside dataset')
    raw = ledger_path.read_bytes()
    ledger = json.loads(raw)
    if not validate_ledger(ledger, binding)['valid']:
        raise ValueError('Invalid original ledger')
    rows = {row['recordKey']: row for row in ledger['decisions']}
    details = record_details(binding)
    for key in group['keys']:
        if rows[key]['decision'] != 'PENDING':
            raise ValueError('Group already has decisions; use the individual queue')
        rows[key].update(reviewed, creatorCredit=details[key]['storedCredit'], decision='ACCEPT')
    result = validate_ledger(ledger, binding)
    if not result['valid']:
        raise ValueError('Invalid batch: ' + '; '.join(sorted(set(result['errors']))))
    ledger.setdefault('batchHistory', []).append({
        'groupId':group_id, 'recordKeys':group['keys'], 'auditSHA256':sha256_bytes(audit_bytes),
        'previousLedgerSHA256':sha256_bytes(raw), **reviewed,
    })
    private_json(out, ledger)
    return result['summary']


def generate(dataset,audit_path,parent):
    b=package_binding(dataset); audit_bytes=audit_path.read_bytes(); audit=json.loads(audit_bytes)
    oa,ga=prior_audit(b,audit); d=record_details(b); ledger=pending_ledger(b)
    geo=check(b['snapshot']); summary={'status':'HOLD','publicationApproved':False,'review':validate_ledger(ledger,b)['summary'],'priorObservationMetadata':dict(collections.Counter(x['status'] for x in oa.values())),'priorGalleryMetadata':dict(collections.Counter(x['status'] for x in ga.values())),'geoGapRecords':len(geo['gaps']),'geoInvalidRecords':len(geo['issues']),'staticStoryOracleProviderRights':'HOLD','networkRequests':0}
    # PENDING always; previous metadata matching cannot be turned into approval.
    if not validate_ledger(ledger,b)['valid']: raise ValueError('Invalid pending ledger')
    parent=parent.resolve(); dataset=dataset.resolve()
    if parent==dataset or dataset in parent.parents: raise ValueError('Output cannot be inside the dataset')
    out=Path(tempfile.mkdtemp(prefix='bloomatlas-dcore-review-',dir=parent))
    private_json(out/'review-ledger.pending.json',ledger); private_json(out/'geo-review.private.json',geo)
    assessments = []
    for row in ledger['decisions']:
        key, category = row['recordKey'], row['category']
        detail = d[key]
        if category in ('observation_license', 'photo_license'):
            source = oa[key.split(':')[1]]
            task = 'Confirm exact licence version, attribution and open location or photo suitability'
        elif category == 'gallery_rights':
            _, species_id, rank = key.split(':')
            source = ga[(species_id, int(rank))]
            task = 'Confirm visual identity, permitted use and attribution'
        else:
            source = None
            task = 'Confirm the independent summary and each source'
        metadata = source['status'] if source else 'source_links_prepared'
        issues = list(source.get('issues', [])) if source else []
        exact = license_pair(detail['storedLicense'], detail['storedLicenseUrl'])
        licence_hint = detail['storedLicense'] if exact and metadata == 'metadata_match' else ''
        assessments.append({
            'recordKey':key, 'category':category, 'speciesId':row['speciesId'],
            'metadataStatus':metadata, 'issues':issues,
            'sourceUrls':detail['urls'], 'exactLicenseHint':licence_hint,
            'licenseUrlHint':detail['storedLicenseUrl'] if licence_hint else '',
            'manualTask':task, 'decision':row['decision'],
        })
    assessments.sort(key=lambda row: (row['metadataStatus'] not in ('hold', 'error'),
                                       row['speciesId'], row['category'], row['recordKey']))
    private_json(out/'review-assessment.private.json', {
        'manifestSHA256':b['manifestSHA256'], 'auditSHA256':sha256_bytes(audit_bytes),
        'auditCheckedAt':audit['summary'].get('checkedAt'), 'records':assessments,
    })
    summary['assessment'] = dict(collections.Counter(row['metadataStatus'] for row in assessments))
    with (out/'review_queue.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows({k:safe_csv_cell(v) for k,v in r.items()} for r in ledger['decisions'])
    observations = collections.Counter(row['speciesId'] for row in b['snapshot']['observations'])
    metadata_holds = collections.Counter(row['speciesId'] for row in [*oa.values(), *ga.values()] if row['status'] != 'metadata_match')
    geography_gaps = collections.Counter(row['speciesId'] for row in geo['gaps'])
    with (out/'review_priorities.csv').open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['speciesId', 'scientificName', 'metadataHolds', 'geographyGaps', 'observationAndPhotoDecisions', 'galleryDecisions', 'nameOriginDecisions'])
        for row in sorted(b['snapshot']['species'], key=lambda s: (-metadata_holds[s['id']], -geography_gaps[s['id']], s['id'])):
            sid = row['id']
            w.writerow([safe_csv_cell(sid), safe_csv_cell(row['scientificName']), metadata_holds[sid],
                        geography_gaps[sid], observations[sid] * 2, 2, 1])
    esc=lambda x:html.escape(str(x),quote=True)
    batches = review_groups(b, audit_bytes)
    private_json(out/'review-groups.private.json', batches)
    grouped_keys = {key for group in batches.values() for key in group['keys']}
    summary.update(batchGroups=len(batches), batchEligibleRecords=len(grouped_keys))
    assessments_by_key = {row['recordKey']:row for row in assessments}
    sections = [('Individual review and exceptions', [key for key in assessments_by_key if key not in grouped_keys])]
    sections.extend((group['title']+' · '+group_id, group['keys']) for group_id, group in batches.items())
    groups = []
    for title, keys in sections:
        cards = []
        for key in keys:
            q, record = d[key], assessments_by_key[key]
            links = ' | '.join('<a target="_blank" rel="noopener noreferrer" href="'+esc(u)+'">Open source '+str(i+1)+'</a>' for i,u in enumerate(q['urls']))
            metadata = ' · '.join([record['metadataStatus'], *record['issues']])
            licence = record['exactLicenseHint'] or 'Exact version requires confirmation'
            credit = q['storedCredit'] or 'Creator credit missing'
            cards.append('<article><h3>'+esc(key)+'</h3><p>'+esc(q['detail'])+'</p><p>'+esc(metadata)+
                         '<br>Licence: '+esc(licence)+'<br>Creator: '+esc(credit)+'</p><p>'+links+'</p></article>')
        groups.append('<details><summary>'+esc(title)+' ('+str(len(cards))+')</summary>'+''.join(cards)+'</details>')
    (out/'review.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>BloomAtlas private review</title><style>body{font:16px system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem;background:#f4f5ee;color:#254133}article,details{background:white;border:1px solid #c9d6c7;border-radius:8px;padding:1rem;margin:1rem 0}summary{font-weight:bold;cursor:pointer}a{color:#245b44}</style><h1>BloomAtlas — private review</h1><p>All rows are PENDING. Source links open only when clicked. Review the exceptions first. For individually reviewed records edit review_queue.csv. For a fully reviewed group use apply-group with the displayed ID and your explicit evidence. The summary in the output reports remaining decisions. Keep this folder private. Confirm exact licence/version, identity, privacy, suitability and evidence. For independently written name-origin text, use OWN_SUMMARY, blank licence URL, your actual author credit and cite every source in evidenceNote. checkedAt must be an ISO UTC timestamp (e.g. 2026-12-02T00:00:00Z). No automatic approval.</p>'''+''.join(groups),encoding='utf-8')
    if any(package_binding(dataset)[k]!=b[k] for k in ('manifestSHA256','payloadSHA256','packageVersion','snapshotVersion')): raise ValueError('Dataset changed during queue generation')
    private_json(out/'summary.shareable.json',summary)
    return out,summary


def import_queue(dataset,original,queue,out):
    b=package_binding(dataset); ledger=json.loads(original.read_text()); original_result=validate_ledger(ledger,b)
    if not original_result['valid']: raise ValueError('Original ledger binding/structure invalid')
    rows=read_queue(queue); old={r['recordKey']:r for r in ledger['decisions']}
    for r in rows:
        q=old.get(r['recordKey'])
        if not q or any(r[k]!=q[k] for k in ('category','recordKey','speciesId')): raise ValueError('Queue identity mismatch')
    ledger['decisions']=rows
    result=validate_ledger(ledger,b)
    if not result['valid']: raise ValueError('Invalid edited queue: '+ '; '.join(result['errors']))
    if dataset.resolve() in out.resolve().parents: raise ValueError('Output cannot be in dataset')
    private_json(out,ledger)
    return result['summary']


def main():
    os.umask(0o077); p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='action',required=True)
    g=sub.add_parser('generate'); g.add_argument('--dataset',type=Path,required=True);g.add_argument('--audit',type=Path,required=True);g.add_argument('--out-parent',type=Path,default=Path.home())
    i=sub.add_parser('import');
    for k in ('dataset','original','queue','out'): i.add_argument('--'+k,type=Path,required=True)
    batch = sub.add_parser('apply-group')
    for k in ('dataset','audit','ledger','out'):
        batch.add_argument('--'+k,type=Path,required=True)
    for k in ('group','reviewer','checked-at','exact-license-name','license-url','changes-made','evidence-note'):
        batch.add_argument('--'+k,required=True)
    batch.add_argument('--confirm-reviewed',action='store_true',required=True)
    a=p.parse_args()
    if a.action=='generate':
        out,summary=generate(a.dataset,a.audit,a.out_parent);print(json.dumps(summary,indent=2));print('Private review folder:',out);print('[HOLD] Review decisions pending; no publication approval')
    elif a.action=='import': print(json.dumps(import_queue(a.dataset,a.original,a.queue,a.out),indent=2)); print('[HOLD] Structural import only; no publication approval')

    else:
        reviewed = dict(reviewer=a.reviewer, checkedAt=a.checked_at, exactLicenseName=a.exact_license_name,
                        licenseUrl=a.license_url, changesMade=a.changes_made, evidenceNote=a.evidence_note)
        print(json.dumps(apply_group(a.dataset,a.audit,a.ledger,a.out,a.group,reviewed),indent=2))

if __name__=='__main__': main()
