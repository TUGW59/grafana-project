import reference from '../../data/reference/countries.v1.json' with { type: 'json' };
import type { Observation } from '../../packages/contracts/mod.ts';

export interface CountryReference {
  iso2: string;
  iso3: string;
  m49: string;
  displayNameEn: string;
  displayNameTr: string;
  scope: 'member_state' | 'observer_state';
  verifiedAliases: string[];
}

export const countries = reference.countries as CountryReference[];
const byCode = new Map(countries.map(country => [country.iso2, country]));
const key = (value: string) => value.normalize('NFKC').trim().replace(/\s+/g, ' ').toLocaleLowerCase('en');
const byAlias = new Map<string, CountryReference>();
for (const country of countries) {
  for (const alias of [country.iso2, country.iso3, country.displayNameEn, country.displayNameTr, ...country.verifiedAliases]) {
    const normalized = key(alias);
    const prior = byAlias.get(normalized);
    if (prior && prior.iso2 !== country.iso2) throw new Error(`Ambiguous country alias: ${alias}`);
    byAlias.set(normalized, country);
  }
}

/** Exact, reviewed aliases only. Territories and unknown labels stay unresolved. */
export function normalizeCountry(value: string | null | undefined): CountryReference | null {
  return value ? byAlias.get(key(value)) ?? null : null;
}

export function countryByCode(code: string): CountryReference | null {
  return byCode.get(code.toUpperCase()) ?? null;
}

export function countryCoverage(observations: Observation[]) {
  const counts = new Map<string, { observations: number; species: Set<string> }>();
  let unknownObservations = 0;
  for (const observation of observations) {
    const country = normalizeCountry(observation.country);
    if (!country) { unknownObservations++; continue; }
    const count = counts.get(country.iso2) ?? { observations: 0, species: new Set<string>() };
    count.observations++;
    count.species.add(observation.speciesId);
    counts.set(country.iso2, count);
  }
  const items = countries.map(country => ({
    iso2: country.iso2, iso3: country.iso3, m49: country.m49,
    displayNameEn: country.displayNameEn, displayNameTr: country.displayNameTr,
    scope: country.scope, observationCount: counts.get(country.iso2)?.observations ?? 0,
    speciesCount: counts.get(country.iso2)?.species.size ?? 0,
  }));
  return { items, representedCountries: counts.size, unrepresentedCountries: countries.length - counts.size,
    knownCountryObservations: observations.length - unknownObservations, unknownCountryObservations: unknownObservations };
}
