import { type BloomAtlasSnapshot, validateSnapshot } from '../../packages/contracts/mod.ts';
import { validateStoryDataset } from './stories.ts';
import { validateGallery } from './gallery.ts';

export const datasetFiles = ['bloomatlas.json', 'name-origins.json', 'gallery.json'] as const;
type Reader = (name: string) => Promise<Uint8Array>;
const candidateStatus = 'candidate_not_publication_approved';

// Paket bütünlüğü yayın onayı değildir. Mevcut panel sözleşmesi aynen korunur.
export function validatePreviewInputs(snapshot: BloomAtlasSnapshot, story: Parameters<typeof validateStoryDataset>[0], gallery: Parameters<typeof validateGallery>[0]) {
  const errors = validateSnapshot(snapshot);
  if (errors.length) { throw new Error(`Invalid snapshot: ${errors.join('; ')}`); }
  if (snapshot.manifest.mode !== 'verified' || !snapshot.manifest.dataVersion.includes('candidate') || !snapshot.observations.length ||
      snapshot.observations.some(o => o.source !== 'iNaturalist' || o.demo !== false)) {
    throw new Error('Expected nonempty local candidate snapshot');
  }
  return { snapshot, stories: validateStoryDataset(story, snapshot.species), gallery: validateGallery(gallery, snapshot.species) };
}

export async function sha256(bytes: Uint8Array): Promise<string> {
  const hash = await crypto.subtle.digest('SHA-256', Uint8Array.from(bytes));
  return Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, '0')).join('');
}

function parse(bytes: Uint8Array, name: string) {
  try { return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes)); }
  catch { throw new Error(`Invalid UTF-8/JSON: ${name}`); }
}

// Yalnız sabit dosya adları okunur. Manifest'ten yol veya URL alınmaz.
export async function loadDataset(read: Reader) {
  const get = async (name: string) => {
    try { return await read(name); }
    catch { throw new Error(`Required dataset file unavailable: ${name}`); }
  };
  const manifest = parse(await get('manifest.json'), 'manifest.json');
  if (!manifest || manifest.schemaVersion !== 1 || manifest.status !== candidateStatus ||
      typeof manifest.packageVersion !== 'string' || !manifest.packageVersion.includes('candidate') ||
      !manifest.files || Object.keys(manifest.files).length !== datasetFiles.length) {
    throw new Error('Invalid or unsupported package manifest');
  }
  const payload = [];
  for (const name of datasetFiles) {
    const expected = manifest.files[name];
    if (typeof expected !== 'string' || !/^[a-f0-9]{64}$/.test(expected)) { throw new Error(`Missing/invalid SHA256: ${name}`); }
    const bytes = await get(name);
    if (await sha256(bytes) !== expected) { throw new Error(`Dataset hash mismatch: ${name}`); }
    payload.push(parse(bytes, name));
  }
  const data = validatePreviewInputs(payload[0], payload[1], payload[2]);
  const counts = { species: data.snapshot.species.length, observations: data.snapshot.observations.length, stories: data.stories.items.length, gallery: data.gallery.items.length };
  for (const [key, value] of Object.entries(counts)) {
    if (manifest.counts?.[key] !== value) { throw new Error(`Dataset count mismatch: ${key}`); }
  }
  if (manifest.snapshotVersion !== data.snapshot.manifest.dataVersion) { throw new Error('Snapshot version mismatch'); }
  return { ...data, counts, packageVersion: manifest.packageVersion as string };
}
