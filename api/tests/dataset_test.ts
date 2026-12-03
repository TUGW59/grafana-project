import { datasetFiles, loadDataset, sha256 } from '../src/dataset.ts';
const encoder = new TextEncoder();
const status = 'candidate_not_publication_approved';
async function fixture() {
  // Tamamen sentetik test girdileri; gerçek gözlem veya fotoğraf olarak sunulmaz.
  const species = [{id:'test', scientificName:'Test plant', commonName:'Test', family:null, sources:[]}];
  const snapshot = {manifest:{mode:'verified', dataVersion:'test-candidate'}, species, observations:[{id:'test-1',speciesId:'test',source:'iNaturalist',demo:false,latitude:0,longitude:0,observedAt:'2026-01-01',observationMonth:1,photoUrl:null,sourceUrl:'https://example.invalid/test'}]};
  const stories = {dataVersion:'test',status,items:[{speciesId:'test',scientificName:'Test plant',nameOrigin:{text:'Test',scope:'Test',status:'source_checked_draft',sources:[{publisher:'Test',url:'https://example.invalid/test',accessedAt:'2026-01-01'}]}}]};
  const row = {speciesId:'test',scientificName:'Test plant',rank:1,fileTitle:'File:Test.jpg',filePage:'https://commons.wikimedia.org/wiki/File:Test.jpg',previewUrl:'https://upload.wikimedia.org/wikipedia/commons/a/ab/Test.jpg',width:900,height:800,artist:'Example',credit:'Test',licenseName:'CC BY-SA 4.0',licenseUrl:'https://creativecommons.org/licenses/by-sa/4.0',status:'metadata_shortlisted_pending_visual_review'};
  const gallery = {dataVersion:'test',status,items:[row,{...row,rank:2,filePage:'https://commons.wikimedia.org/wiki/File:Test2.jpg'}]};
  const files = new Map<string, Uint8Array>();
  const set = (name:string,value:unknown) => files.set(name,encoder.encode(JSON.stringify(value)));
  const manifest = {schemaVersion:1,status,packageVersion:'test-candidate',snapshotVersion:'test-candidate',counts:{species:1,observations:1,stories:1,gallery:2},files:{} as Record<string,string>};
  const writeManifest = async () => { for (const name of datasetFiles) { manifest.files[name] = await sha256(files.get(name)!); } set('manifest.json',manifest); };
  set('bloomatlas.json',snapshot);set('name-origins.json',stories);set('gallery.json',gallery);await writeManifest();
  const read = async (name:string) => {const bytes=files.get(name);if(!bytes){throw new Error('Missing');}return bytes;};
  return {files, read, set, manifest, snapshot, stories, gallery, writeManifest};
}
function assert(value:unknown){if(!value){throw new Error('Assertion failed');}}
async function rejects(fn:()=>Promise<unknown>, message:string){try{await fn();}catch(e){assert(String(e).includes(message));return;}throw new Error('Expected rejection: '+message);}
Deno.test('loads all collections with hashes and exact counts',async()=>{const f=await fixture();const d=await loadDataset(f.read);assert(d.counts.gallery===2&&d.counts.observations===1);});
Deno.test('candidate status is independent of version names', async () => {
  const f = await fixture();
  f.snapshot.manifest.dataVersion = '2026.12';
  f.manifest.snapshotVersion = '2026.12';
  f.manifest.packageVersion = 'package-07';
  f.set('bloomatlas.json', f.snapshot);
  await f.writeManifest();
  const loaded = await loadDataset(f.read);
  assert(loaded.status === status && loaded.packageVersion === 'package-07');
});
Deno.test('missing file fails without fallback',async()=>{const f=await fixture();f.files.delete('gallery.json');await rejects(()=>loadDataset(f.read),'Required dataset file unavailable: gallery.json');});
Deno.test('modified data fails hash check',async()=>{const f=await fixture();f.set('gallery.json',{});await rejects(()=>loadDataset(f.read),'hash mismatch');});
Deno.test('wrong manifest status fails',async()=>{const f=await fixture();f.set('manifest.json',{...f.manifest,status:'approved'});await rejects(()=>loadDataset(f.read),'Invalid or unsupported');});
Deno.test('mismatched count fails',async()=>{const f=await fixture();f.manifest.counts.observations=2;await f.writeManifest();await rejects(()=>loadDataset(f.read),'count mismatch');});
Deno.test('wrong species story fails even with correct hash',async()=>{const f=await fixture();f.stories.items[0].scientificName='Wrong';f.set('name-origins.json',f.stories);await f.writeManifest();await rejects(()=>loadDataset(f.read),'Invalid story item');});
Deno.test('demo snapshot cannot enter candidate loader',async()=>{const f=await fixture();f.snapshot.manifest.mode='demo';f.set('bloomatlas.json',f.snapshot);await f.writeManifest();await rejects(()=>loadDataset(f.read),'Invalid snapshot');});
Deno.test('manifest cannot redirect to arbitrary files',async()=>{const f=await fixture();delete f.manifest.files['gallery.json'];f.manifest.files['../private.json']='a'.repeat(64);f.set('manifest.json',f.manifest);await rejects(()=>loadDataset(f.read),'Missing/invalid SHA256: gallery.json');});
