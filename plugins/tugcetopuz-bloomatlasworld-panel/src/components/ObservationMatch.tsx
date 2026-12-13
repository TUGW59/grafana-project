import React, { useMemo } from 'react';
import type { PreviewObservation } from '../adapters/previewRows';
import { rankObservationMatches } from '../utils/observationMatch';

const labels = { biome: 'Biome', continent: 'Continent', month: 'Observation month' };

interface Props {
  observations: PreviewObservation[];
  selected: PreviewObservation;
  scientific: (id: string) => string;
  onSelect: (id: string) => void;
}

export function ObservationMatch({ observations, selected, scientific, onSelect }: Props) {
  const matches = useMemo(() => rankObservationMatches(selected, observations).slice(0, 3), [observations, selected]);
  return (
    <section aria-label="Observation Match" style={{ marginTop: 16, borderTop: '1px solid #cbd4c7', paddingTop: 12 }}>
      <h3 style={{ fontFamily: 'Georgia' }}>Observation Match</h3>
      {matches.length === 0 ? (
        <p role="status">No match with two comparable features and a positive score in this view.</p>
      ) : (
        <ul style={{ paddingLeft: 20 }}>
          {matches.map(({ row, evidence, coverage }) => (
            <li key={row.id} style={{ marginBottom: 8 }}>
              <button
                type="button"
                onClick={() => onSelect(row.id)}
                style={{
                  color: '#244d38',
                  background: '#fffdf7',
                  border: '1px solid #aebfa9',
                  borderRadius: 6,
                  padding: '5px 9px',
                }}
              >
                {scientific(row.speciesId)} · {row.country || 'Unknown country'}
              </button>
              <small>
                {evidence
                  .map(
                    (item) =>
                      `${labels[item.feature]} ${
                        item.feature === 'month'
                          ? `${Math.round(item.similarity * 100)}% similar`
                          : item.similarity > 0
                            ? 'matches'
                            : 'differs'
                      }`
                  )
                  .join(' · ')}{' '}
                · {Math.round(coverage * 100)}% feature coverage
              </small>
            </li>
          ))}
        </ul>
      )}
      <p style={{ fontSize: 12 }}>
        Ranks the observations shown by biome, continent and time of year. Observation month does not indicate
        flowering.
      </p>
    </section>
  );
}
