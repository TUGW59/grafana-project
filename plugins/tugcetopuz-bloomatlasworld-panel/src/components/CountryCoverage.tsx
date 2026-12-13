import React, { useMemo } from 'react';
import type { PanelData } from '@grafana/data';
import { frameRows, str } from '../adapters/frameRows';

interface Props {
  data: PanelData;
  unknownCount: number;
  onCountry: (code: string) => void;
}

export function CountryCoverage({ data, unknownCount, onCountry }: Props) {
  const countries = useMemo(
    () =>
      frameRows(data, 'D')
        .map((row) => ({
          code: str(row.iso2),
          name: str(row.displayNameEn),
          observations: Number(row.observationCount) || 0,
          species: Number(row.speciesCount) || 0,
        }))
        .filter((row) => /^[A-Z]{2}$/.test(row.code)),
    [data]
  );
  const represented = countries.filter((row) => row.observations > 0).length;
  const ordered = [...countries].sort((a, b) => b.observations - a.observations || a.name.localeCompare(b.name));
  return (
    <section
      aria-label="Country coverage"
      style={{ background: '#fffdf7', border: '1px solid #d1d9c9', borderRadius: 14, padding: 18 }}
    >
      <h2 style={{ fontFamily: 'Georgia', marginTop: 0 }}>Country Coverage</h2>
      {countries.length !== 195 ? (
        <p role="status">Country coverage data unavailable.</p>
      ) : (
        <>
          <p>
            {represented} of 195 countries represented · {195 - represented} without country-tagged observations ·{' '}
            {unknownCount} observations with unknown or unresolved country.
          </p>
          <p style={{ fontSize: 12 }}>
            Scope: 193 UN member states plus the Holy See and State of Palestine. Territories are outside this
            denominator. Zero means no tagged observation in this dataset, not absence of flowers.
          </p>
          <div style={{ maxHeight: 520, overflow: 'auto' }}>
            <table style={{ borderCollapse: 'collapse', width: '100%', minWidth: 340, textAlign: 'left' }}>
              <thead>
                <tr>
                  <th scope="col">Country</th>
                  <th scope="col">Observations</th>
                  <th scope="col">Species</th>
                </tr>
              </thead>
              <tbody>
                {ordered.map((country) => (
                  <tr key={country.code} style={{ borderTop: '1px solid #d1d9c9' }}>
                    <td style={{ padding: '6px 8px 6px 0' }}>
                      {country.observations > 0 ? (
                        <button
                          type="button"
                          onClick={() => onCountry(country.code)}
                          style={{
                            background: 'none',
                            border: 0,
                            padding: 0,
                            color: '#245a3b',
                            textDecoration: 'underline',
                            cursor: 'pointer',
                            textAlign: 'left',
                          }}
                        >
                          {country.name} ({country.code})
                        </button>
                      ) : (
                        `${country.name} (${country.code})`
                      )}
                    </td>
                    <td>{country.observations}</td>
                    <td>{country.species}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </section>
  );
}
