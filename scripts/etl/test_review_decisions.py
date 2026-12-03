import datetime as dt
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from check_geography import check, project
from review_decisions import package_binding, required_records, validate_ledger, record_details, pending_ledger, license_pair, read_queue
from release_gate import validate_decision
from prepare_review import apply_group, generate, import_queue, review_groups
from review_decisions import sha256_bytes


def candidate(root: Path) -> None:
    status = 'candidate_not_publication_approved'
    species = {'id': 'test', 'scientificName': 'Test plant', 'commonName': 'Test', 'family': None, 'sources': []}
    observation = {'id': 'inat-1', 'speciesId': 'test', 'source': 'iNaturalist', 'demo': False, 'latitude': 0, 'longitude': 0, 'observedAt': '2026-01-01', 'observationMonth': 1, 'photoUrl': 'https://inaturalist-open-data.s3.amazonaws.com/photos/2/square.jpg', 'photoLicense': 'CC0', 'photoAttribution': 'A', 'photoSourceUrl': 'https://www.inaturalist.org/photos/2', 'sourceUrl': 'https://www.inaturalist.org/observations/1', 'observationLicense': 'CC BY', 'observer': 'A', 'country': None, 'continent': None, 'biome': None, 'ecoregion': None}
    snapshot = {'manifest': {'mode': 'verified', 'dataVersion': 'candidate-test', 'sourceVersions': {}}, 'species': [species], 'observations': [observation]}
    story = {'status': status, 'items': [{'speciesId': 'test', 'scientificName': 'Test plant', 'nameOrigin': {'text': 'Test', 'scope': 'Test', 'status': 'source_checked_draft', 'sources': [{'publisher': 'Example', 'url': 'https://example.org/story', 'accessedAt': '2026-01-01'}]}}]}
    image = {'speciesId': 'test', 'scientificName': 'Test plant', 'rank': 1, 'fileTitle': 'File:Test.jpg', 'filePage': 'https://commons.wikimedia.org/wiki/File:Test.jpg', 'previewUrl': 'https://upload.wikimedia.org/wikipedia/commons/a/a/Test.jpg', 'width': 900, 'height': 800, 'artist': 'A', 'credit': 'C', 'licenseName': 'CC BY 4.0', 'licenseUrl': 'https://creativecommons.org/licenses/by/4.0', 'status': 'metadata_shortlisted_pending_visual_review'}
    gallery = {'status': status, 'items': [image, dict(image, rank=2, fileTitle='File:Test2.jpg', filePage='https://commons.wikimedia.org/wiki/File:Test2.jpg')]}
    values = {'bloomatlas.json': snapshot, 'name-origins.json': story, 'gallery.json': gallery}
    hashes = {}
    for name, value in values.items():
        raw = json.dumps(value).encode()
        (root / name).write_bytes(raw)
        hashes[name] = hashlib.sha256(raw).hexdigest()
    manifest = {'schemaVersion': 1, 'status': status, 'packageVersion': 'candidate-test', 'snapshotVersion': 'candidate-test', 'counts': {'species': 1, 'observations': 1, 'stories': 1, 'gallery': 2}, 'files': hashes}
    (root / 'manifest.json').write_text(json.dumps(manifest))


def accepted_ledger(binding):
    ledger = pending_ledger(binding)
    details = record_details(binding)
    for row in ledger['decisions']:
        d = details[row['recordKey']]
        row.update(checkedAt='2025-01-01T00:00:00Z', changesMade='none', evidenceNote='manual check ' + ' '.join(d['urls']), reviewer='review owner', decision='ACCEPT')
        if row['category'] == 'name_origin':
            row.update(exactLicenseName='OWN_SUMMARY', licenseUrl='', creatorCredit='summary author')
        elif d['storedLicense'] == 'CC0':
            row.update(exactLicenseName='CC0 1.0', licenseUrl='https://creativecommons.org/publicdomain/zero/1.0/', creatorCredit=d['storedCredit'])
        else:
            row.update(exactLicenseName='CC BY 4.0', licenseUrl='https://creativecommons.org/licenses/by/4.0/', creatorCredit=d['storedCredit'])
    return ledger


class ReviewDecisionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        candidate(self.root)
        self.binding = package_binding(self.root)
        self.ledger = accepted_ledger(self.binding)

    def tearDown(self):
        self.tmp.cleanup()

    def test_exact_inventory_is_hash_bound(self):
        result = validate_ledger(self.ledger, self.binding)
        self.assertTrue(result['valid'])
        self.assertEqual(result['summary']['required'], 5)

    def test_pending_and_missing_are_not_passes(self):
        self.ledger['decisions'][0]['decision'] = 'PENDING'
        self.ledger['decisions'].pop()
        result = validate_ledger(self.ledger, self.binding)
        self.assertFalse(result['valid'])
        self.assertTrue(any('missing required' in item for item in result['errors']))

    def test_duplicate_unknown_and_unsafe_accept_are_rejected(self):
        self.ledger['decisions'].append(dict(self.ledger['decisions'][0]))
        self.ledger['decisions'][1]['recordKey'] = 'unknown:x'
        self.ledger['decisions'][2]['licenseUrl'] = 'http://unsafe.example'
        result = validate_ledger(self.ledger, self.binding)
        self.assertFalse(result['valid'])
        self.assertTrue(any('duplicate' in item for item in result['errors']))
        self.assertTrue(any('unknown' in item for item in result['errors']))
        self.assertTrue(any('HTTPS' in item for item in result['errors']))

    def test_decision_requires_valid_ledger_and_exact_hashes(self):
        raw = json.dumps(self.ledger, sort_keys=True).encode()
        decision = {'schemaVersion': 1, 'scope': 'local_review', 'status': 'APPROVED', 'owner': 'owner', 'approvedAt': '2025-01-01T00:00:00+00:00', 'packageVersion': self.binding['packageVersion'], 'snapshotVersion': self.binding['snapshotVersion'], 'manifestSHA256': self.binding['manifestSHA256'], 'payloadSHA256': self.binding['payloadSHA256'], 'ledgerSHA256': hashlib.sha256(raw).hexdigest(), 'blockers': []}
        self.assertEqual(validate_decision(decision, self.binding, raw, validate_ledger(self.ledger, self.binding), "local_review"), [])
        decision['payloadSHA256'] = {}
        self.assertIn('payload hash mismatch', validate_decision(decision, self.binding, raw, validate_ledger(self.ledger, self.binding), "local_review"))

    def test_projection_is_offline_and_nulls_stay_null(self):
        self.assertEqual(project(0, 0), (480.0, 240.0))
        report = check(self.binding['snapshot'])
        self.assertEqual(report['status'], 'REVIEW_REQUIRED')
        self.assertEqual(len(report['gaps']), 1)
        self.assertIsNone(self.binding['snapshot']['observations'][0]['country'])

    def test_pending_inventory_is_valid_not_approved(self):
        r=validate_ledger(pending_ledger(self.binding),self.binding)
        self.assertTrue(r['valid']); self.assertEqual(r['summary']['byDecision'],{'PENDING':5})

    def test_unrelated_source_and_wrong_licence_rejected(self):
        self.ledger['decisions'][0].update(sourceUrl='https://example.org/source', exactLicenseName='Not a licence', licenseUrl='https://example.org/terms')
        self.assertFalse(validate_ledger(self.ledger,self.binding)['valid'])
        self.assertIsNone(license_pair('CC BY 4.0','https://creativecommons.org/licenses/by/3.0/'))

    def test_placeholder_and_bad_date_rejected(self):
        self.ledger['decisions'][0].update(reviewer='placeholder',checkedAt='not-a-date')
        self.assertFalse(validate_ledger(self.ledger,self.binding)['valid'])

    def test_scope_and_distribution_blocked(self):
        raw=json.dumps(self.ledger).encode()
        d={'schemaVersion':1,'scope':'public_distribution','status':'APPROVED','owner':'owner','approvedAt':'2025-01-01T00:00:00Z','ledgerSHA256':sha256_bytes(raw),'blockers':[],**{k:self.binding[k] for k in ('packageVersion','snapshotVersion','manifestSHA256','payloadSHA256')}}
        r=validate_ledger(self.ledger,self.binding)
        self.assertIn('scope mismatch',validate_decision(d,self.binding,raw,r,'cats_distribution'))
        self.assertTrue(any('distribution HOLD' in e for e in validate_decision(d,self.binding,raw,r,'public_distribution')))
        d['approvedAt']='not-a-date';self.assertIn('invalid approvedAt',validate_decision(d,self.binding,raw,r,'public_distribution'))

    def test_wrong_gallery_credit_and_story_source_rejected(self):
        for row in self.ledger['decisions']:
            if row['category']=='gallery_rights': row['creatorCredit']='not the artist'
            if row['category']=='name_origin': row['evidenceNote']='no source'
        self.assertFalse(validate_ledger(self.ledger,self.binding)['valid'])

    def test_malformed_types_fail_closed(self):
        self.ledger['decisions'][0]['recordKey']=[]
        self.assertFalse(validate_ledger(self.ledger,self.binding)['valid'])

    def test_generate_import_and_hash_binding(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            parent=Path(temp); audit=parent/'audit.json'
            a={'summary':{'packageVersion':self.binding['packageVersion'],'inputHashes':self.binding['payloadSHA256'],'counts':{'species':1,'observations':1,'stories':1,'gallery':2}},'observations':[{'id':'inat-1','speciesId':'test','status':'metadata_match'}],'gallery':[{'speciesId':'test','rank':i,'fileTitle':('File:Test.jpg' if i==1 else 'File:Test2.jpg'),'status':'metadata_match'} for i in (1,2)]}
            audit.write_text(json.dumps(a)); out,summary=generate(self.root,audit,parent)
            self.assertEqual(summary['review']['byDecision'],{'PENDING':5}); self.assertEqual(summary['publicationApproved'],False)
            assessment = json.loads((out/'review-assessment.private.json').read_text())
            self.assertEqual(assessment['auditSHA256'], sha256_bytes(audit.read_bytes()))
            self.assertEqual(len(assessment['records']), 5)
            self.assertTrue(all(row['decision'] == 'PENDING' for row in assessment['records']))
            group_id = next(key for key, group in review_groups(self.binding, audit.read_bytes()).items()
                            if group['keys'] == ['observation:inat-1'])
            reviewed = {k:v for k,v in self.ledger['decisions'][0].items()
                        if k in ('reviewer','checkedAt','exactLicenseName','licenseUrl','evidenceNote','changesMade')}
            batch = parent/'batch.json'
            stats = apply_group(self.root, audit, out/'review-ledger.pending.json', batch, group_id, reviewed)
            self.assertEqual(stats['byDecision'], {'ACCEPT':1, 'PENDING':4})
            self.assertEqual(json.loads(batch.read_text())['batchHistory'][0]['groupId'], group_id)
            with self.assertRaises(ValueError):
                apply_group(self.root, audit, batch, parent/'duplicate.json', group_id, reviewed)

            result=import_queue(self.root,out/'review-ledger.pending.json',out/'review_queue.csv',out/'imported.json')
            self.assertEqual(result['byDecision'],{'PENDING':5})
            with self.assertRaises(FileExistsError): import_queue(self.root,out/'review-ledger.pending.json',out/'review_queue.csv',out/'imported.json')
            a['summary']['packageVersion']='wrong';audit.write_text(json.dumps(a))
            with self.assertRaises(ValueError): generate(self.root,audit,parent)


if __name__ == '__main__':
    unittest.main()
