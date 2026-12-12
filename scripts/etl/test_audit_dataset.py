import copy
import json
import hashlib
import tempfile
import unittest
from unittest.mock import Mock
from pathlib import Path
from audit_dataset import check_observation, check_gallery, load_package, generate_reports, run_audit

S = {'id':'example','scientificName':'Example test','sources':[{'url':'https://www.inaturalist.org/taxa/1'}]}
O = dict(id='inat-123',speciesId='example',source='iNaturalist',demo=False,sourceUrl='https://www.inaturalist.org/observations/123', latitude=40,longitude=20,observedAt='2026-01-01',observer='Example',observationLicense='CC BY',photoSourceUrl='https://www.inaturalist.org/photos/1234',photoUrl='https://inaturalist-open-data.s3.amazonaws.com/photos/1234/square.jpg',photoLicense='CC0',photoAttribution='Example credit',country=None,continent=None,biome=None,ecoregion=None)
R = dict(id=123,obscured=False,geoprivacy=None,taxon_geoprivacy=None,quality_grade='research',captive=False,taxon={'id':1,'name':'Example test','is_active':True},geojson={'type':'Point','coordinates':[20,40]},observed_on='2026-01-01',license_code='cc-by',user={'name':'Example'},photos=[dict(id=1234,url=O['photoUrl'],license_code='cc0',attribution='Example credit')])
G = dict(speciesId='example',scientificName='Example test',rank=1,fileTitle='File:Example.jpg',filePage='https://commons.wikimedia.org/wiki/File:Example.jpg',previewUrl='https://upload.wikimedia.org/wikipedia/commons/a/a0/Example.jpg',width=1000,height=900,artist='Example author',credit='Own work',licenseName='CC BY-SA 4.0',licenseUrl='https://creativecommons.org/licenses/by-sa/4.0')
P = {'title':G['fileTitle'],'imageinfo':[dict(url=G['previewUrl'],width=1000,height=900,extmetadata={k:{'value':v} for k,v in [('LicenseUrl',G['licenseUrl']),('LicenseShortName',G['licenseName']),('Artist','<b>Example author</b>'),('Credit','Own work')]})]}

class AuditTests(unittest.TestCase):
    def test_observation_valid_metadata_not_publication(self):
        r=check_observation(O,S,R); self.assertEqual(r['status'],'metadata_match'); self.assertEqual(r['exactLicenseVersions'],'manual_review_required')
    def test_privacy_and_coordinate_change(self):
        r=copy.deepcopy(R); r['obscured']=True; r['geojson']['coordinates'][0]+=1
        out=check_observation(O,S,r); self.assertIn('location_not_open',out['issues']); self.assertIn('coordinates_changed_or_missing',out['issues'])
    def test_separate_license_checks(self):
        r=copy.deepcopy(R);r['license_code']='cc-by-nc';r['photos'][0]['license_code']='cc-by'
        out=check_observation(O,S,r); self.assertIn('observation_license_changed_or_missing',out['issues']);self.assertIn('photo_license_changed_or_missing',out['issues'])
    def test_taxon_and_credit(self):
        r=copy.deepcopy(R);r['taxon']['id']=2;r['user']['name']='Different';r['photos'][0]['attribution']='Different'
        self.assertEqual(set(check_observation(O,S,r)['issues']),{'taxonomy_changed','observer_credit_changed_or_missing','photo_credit_changed_or_missing'})
    def test_photo_missing(self):
        r=copy.deepcopy(R);r['photos']=[];self.assertIn('photo_missing',check_observation(O,S,r)['issues'])
    def test_gallery_match_requires_visual(self):
        r=check_gallery(G,P);self.assertEqual(r['status'],'metadata_match');self.assertEqual(r['visualReview'],'pending')
    def test_gallery_wikimedia_thumbnail_host(self):
        g=copy.deepcopy(G);p=copy.deepcopy(P)
        g['previewUrl']='https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a0/Example.jpg/1000px-Example.jpg'
        p['imageinfo'][0]['thumburl']=g['previewUrl']
        self.assertEqual(check_gallery(g,p)['status'],'metadata_match')
    def test_gallery_license_change(self):
        p=copy.deepcopy(P);p['imageinfo'][0]['extmetadata']['LicenseUrl']['value']='https://creativecommons.org/licenses/by/3.0/'
        self.assertIn('license_changed_or_missing',check_gallery(G,p)['issues'])
    def test_gallery_cc0_deed_matches_canonical_candidate(self):
        g=copy.deepcopy(G);p=copy.deepcopy(P)
        g['licenseName']='CC0 1.0';g['licenseUrl']='https://creativecommons.org/publicdomain/zero/1.0'
        p['imageinfo'][0]['extmetadata']['LicenseShortName']['value']='CC0'
        p['imageinfo'][0]['extmetadata']['LicenseUrl']['value']='http://creativecommons.org/publicdomain/zero/1.0/deed.en'
        self.assertEqual(check_gallery(g,p)['status'],'metadata_match')
    def test_gallery_wrong_image(self):
        p=copy.deepcopy(P);p['imageinfo'][0]['url']='https://upload.wikimedia.org/wikipedia/commons/a/a0/Different.jpg'
        self.assertIn('preview_url_needs_review',check_gallery(G,p)['issues'])
    def test_batched_observation_response_matches_ids_and_holds_missing(self):
        client = Mock()
        client.get.return_value = {'results': [R]}
        other = dict(O, id='inat-999')
        results, _ = run_audit({'species': [S], 'observations': [other, O]}, {'items': []}, client)
        client.get.assert_called_once_with('https://api.inaturalist.org/v1/observations/999,123')
        self.assertEqual(results[0]['issues'], ['missing_observation'])
        self.assertEqual(results[1]['status'], 'metadata_match')
    def test_manifest_hash_and_report_hold(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); s=dict(manifest=dict(mode='verified',dataVersion='candidate-test',sourceVersions={}),species=[S],observations=[O]);t=dict(status='candidate_not_publication_approved',items=[dict(speciesId='example',scientificName='Example test',nameOrigin=dict(sources=[dict(publisher='Example',url='https://example.org',accessedAt='2026-01-01')]))]);g=dict(status=t['status'],items=[G,dict(G,rank=2)])
            m=dict(schemaVersion=1,status=t['status'],packageVersion='candidate-test',snapshotVersion='candidate-test',counts=dict(species=1,observations=1,stories=1,gallery=2),files={})
            for n,x in [('bloomatlas.json',s),('name-origins.json',t),('gallery.json',g)]:
                b=json.dumps(x).encode();(p/n).write_bytes(b);m['files'][n]=hashlib.sha256(b).hexdigest()
            (p/'manifest.json').write_text(json.dumps(m)); loaded=load_package(p);self.assertEqual(loaded[0],m)
            out=p/'out';out.mkdir();report=generate_reports(out,*loaded,[check_observation(O,S,R)],[check_gallery(G,P),check_gallery(G,P)])
            self.assertEqual(report['status'],'HOLD_not_publication_approved');self.assertEqual(report['geographyMissing']['country'],1)
            (p/'gallery.json').write_text('{}');self.assertRaises(ValueError,load_package,p)

if __name__=='__main__': unittest.main()
