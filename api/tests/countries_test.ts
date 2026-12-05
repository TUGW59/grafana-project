import { countries, countryCoverage, normalizeCountry } from '../src/countries.ts';
import { createApp } from '../src/app.ts';
import type { BloomAtlasSnapshot } from '../../packages/contracts/mod.ts';

const fixture = new URL('../../data/fixtures/demo.snapshot.json', import.meta.url);
const snapshot = JSON.parse(await Deno.readTextFile(fixture)) as BloomAtlasSnapshot;

Deno.test('reviewed country codes are unique and exact aliases do not absorb territories', () => {
  if (countries.length !== 195 || new Set(countries.map(c => c.iso2)).size !== 195) throw new Error('Invalid 195-country scope');
  if (countries.filter(c => c.scope === 'member_state').length !== 193) throw new Error('Invalid member-state scope');
  if (normalizeCountry('Turkey')?.iso2 !== 'TR' || normalizeCountry('Türkiye')?.iso2 !== 'TR' || normalizeCountry('United States of America')?.iso2 !== 'US') throw new Error('Known alias mismatch');
  if (normalizeCountry('Puerto Rico') !== null || normalizeCountry('Turkey, Istanbul') !== null) throw new Error('Territory or subnational label silently remapped');
});

Deno.test('coverage derives counts from observations, not draft baseline', async () => {
  const coverage = countryCoverage(snapshot.observations);
  if (coverage.items.length !== 195 || coverage.knownCountryObservations + coverage.unknownCountryObservations !== snapshot.observations.length) throw new Error('Coverage totals');
  const app = createApp(snapshot);
  const response = await app(new Request('http://localhost/v1/country-coverage')).json();
  if (response.items.length !== 195 || response.knownCountryObservations !== coverage.knownCountryObservations) throw new Error('Coverage endpoint');
});

Deno.test('country filter accepts canonical codes and exact aliases with AND semantics', async () => {
  const app = createApp(snapshot);
  const fetch = async (query: string) => {
    const response = app(new Request(`http://localhost/v1/observations?${query}`));
    return { status: response.status, body: await response.json() };
  };
  const code = await fetch('country=GB');
  const alias = await fetch('country=United%20Kingdom');
  if (code.status !== 200 || code.body.total !== alias.body.total || !code.body.items.every((item: { countryCode: string }) => item.countryCode === 'GB')) throw new Error('Country filter mismatch');
  const combined = await fetch('country=GB&continent=Asia');
  if (combined.body.total !== 0) throw new Error('AND semantics');
  const invalid = await fetch('country=Puerto%20Rico');
  if (invalid.status !== 400 || invalid.body.error.code !== 'INVALID_COUNTRY') throw new Error('Invalid country accepted');
});
