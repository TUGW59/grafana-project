import React, { useMemo, useState } from 'react';
import { css } from '@emotion/css';
import type { PreviewObservation } from '../adapters/previewRows';
import { LAND_PATHS } from '../data/worldLandPaths';
import { mapSpeciesColor, mapSpeciesCounts } from '../utils/mapPresentation';
import { groupObservations, INITIAL_VIEW, point, viewport } from '../utils/observationAnalytics';

interface Props {
  observations: PreviewObservation[];
  selectedId: string;
  scientific: (id: string) => string;
  onSelect: (id: string) => void;
}
const button = css`
  background: #fffdf7;
  color: #244d38;
  border: 1px solid #b8c6b2;
  border-radius: 6px;
  padding: 6px 9px;
  cursor: pointer;
  &:disabled {
    opacity: 0.45;
    cursor: default;
  }
  &:focus-visible {
    outline: 2px solid #81552b;
  }
`;
const marker = css`
  cursor: pointer;
  &:focus-visible {
    outline: 2px solid #81552b;
  }
`;
const legend = css`
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  font-size: 12px;
  color: #365344;
  margin: 6px 0 10px;
`;
const keyItem = css`
  display: inline-flex;
  align-items: center;
  gap: 6px;
`;
const clusterPanel = css`
  border: 1px solid #b7c8af;
  border-radius: 8px;
  background: #edf2e7;
  padding: 12px;
  margin-top: 8px;
  min-width: 0;
  overflow-wrap: anywhere;
`;
const clusterList = css`
  display: grid;
  gap: 6px;
  max-height: 240px;
  overflow: auto;
  margin-top: 8px;
  padding: 2px;
`;
const clusterRow = css`
  display: flex;
  align-items: center;
  gap: 8px;
  text-align: left;
  width: 100%;
  min-width: 0;
  overflow-wrap: anywhere;
  &[aria-pressed='true'] {
    border-color: #315f45;
    background: #dce8d7;
    box-shadow: inset 3px 0 #315f45;
  }
`;
const dot = (color: string) => ({
  display: 'inline-block',
  width: 10,
  height: 10,
  borderRadius: '50%',
  background: color,
  flexShrink: 0,
});
const controls = css`
  display: flex;
  align-items: center;
  gap: 5px;
  flex-wrap: wrap;
  margin-bottom: 8px;
`;

export function ObservationMap({ observations, selectedId, scientific, onSelect }: Props) {
  const [view, setView] = useState(INITIAL_VIEW);
  const [openCluster, setOpenCluster] = useState('');
  const groups = useMemo(() => groupObservations(observations, view.zoom), [observations, view.zoom]);
  const activeGroup = groups.find((g) => g.id === openCluster);
  const speciesCounts = useMemo(() => mapSpeciesCounts(observations), [observations]);
  const selected = observations.find((o) => o.id === selectedId);
  const move = (dx: number, dy: number) => {
    setView((v) => viewport(v.x + (dx * 240) / v.zoom, v.y + (dy * 120) / v.zoom, v.zoom));
    setOpenCluster('');
  };
  const zoom = (factor: number) => {
    setView((v) => viewport(v.x, v.y, v.zoom * factor));
    setOpenCluster('');
  };
  const focus = () => {
    if (selected) {
      const p = point(selected);
      setView(viewport(p.x, p.y, 4));
      setOpenCluster('');
    }
  };
  const selectGroup = (id: string, items: PreviewObservation[]) => {
    if (items.length === 1) {
      onSelect(items[0].id);
      setOpenCluster('');
    } else {
      setOpenCluster((old) => (old === id ? '' : id));
    }
  };
  const scale = view.zoom;
  const viewBox = `${view.x - 480 / scale} ${view.y - 240 / scale} ${960 / scale} ${480 / scale}`;
  return (
    <div>
      <p style={{ margin: '0 0 6px', fontSize: 13 }}>
        <strong>
          {observations.length} observations · {speciesCounts.length} species
        </strong>{' '}
        · Select a marker or cluster to explore.
      </p>
      <div className={legend} aria-label="Map legend">
        <span className={keyItem}>
          <i aria-hidden="true" style={dot('#ad365f')} /> Colored dot = one observation
        </span>
        <span className={keyItem}>
          <i
            aria-hidden="true"
            style={{
              ...dot('#315f45'),
              width: 20,
              height: 20,
              color: '#fff',
              fontStyle: 'normal',
              textAlign: 'center',
              lineHeight: '20px',
            }}
          >
            6
          </i>{' '}
          Number = observations in a cluster
        </span>
        <span className={keyItem}>
          <i
            aria-hidden="true"
            style={{
              ...dot('transparent'),
              width: 16,
              height: 16,
              border: '2px solid #81552b',
              boxSizing: 'border-box',
            }}
          />{' '}
          Selected observation or its cluster
        </span>
      </div>
      <details style={{ marginBottom: 10, fontSize: 12 }}>
        <summary style={{ cursor: 'pointer', color: '#244d38', fontWeight: 600 }}>
          Species color key ({speciesCounts.length})
        </summary>
        <div className={legend}>
          {speciesCounts.map(({ id, count }) => (
            <span className={keyItem} key={id}>
              <i aria-hidden="true" style={dot(mapSpeciesColor(id))} />
              <i>{scientific(id)}</i> ({count})
            </span>
          ))}
        </div>
        <small>
          Colors identify single observations; clusters remain green. Names are always available in the list.
        </small>
      </details>
      <div className={controls} aria-label="Map controls">
        <button className={button} aria-label="Zoom in" disabled={scale >= 8} onClick={() => zoom(2)}>
          +
        </button>
        <button className={button} aria-label="Zoom out" disabled={scale <= 1} onClick={() => zoom(0.5)}>
          −
        </button>
        <button className={button} aria-label="Pan west" disabled={scale <= 1} onClick={() => move(-1, 0)}>
          ←
        </button>
        <button className={button} aria-label="Pan east" disabled={scale <= 1} onClick={() => move(1, 0)}>
          →
        </button>
        <button className={button} aria-label="Pan north" disabled={scale <= 1} onClick={() => move(0, -1)}>
          ↑
        </button>
        <button className={button} aria-label="Pan south" disabled={scale <= 1} onClick={() => move(0, 1)}>
          ↓
        </button>
        <button className={button} disabled={!selected} onClick={focus}>
          Focus selected
        </button>
        <button
          className={button}
          onClick={() => {
            setView(INITIAL_VIEW);
            setOpenCluster('');
          }}
        >
          Reset map
        </button>
        <small aria-live="polite">{scale}×</small>
      </div>
      <svg
        viewBox={viewBox}
        role="group"
        aria-label="World observation map"
        style={{ width: '100%', background: '#e4ebe0', borderRadius: 8, aspectRatio: '2 / 1' }}
      >
        {LAND_PATHS.map((d, i) => (
          <path key={i} d={d} fill="#8da78b" stroke="#e6ece1" strokeWidth={0.6 / scale} fillRule="evenodd" />
        ))}
        {groups.map((g) => {
          if (Math.abs(g.x - view.x) > 480 / scale || Math.abs(g.y - view.y) > 240 / scale) {
            return null;
          }
          const active = g.items.some((o) => o.id === selectedId);
          const multiple = g.items.length > 1;
          const label = multiple
            ? `${g.items.length} nearby observations`
            : `Select ${scientific(g.items[0].speciesId)}`;
          const groupSpecies = mapSpeciesCounts(g.items);
          const tooltip = multiple
            ? `${label} · ${groupSpecies.length} species\n${groupSpecies.map(({ id, count }) => `${scientific(id)} (${count})`).join('\n')}\nSelect to open the observation list.`
            : `${scientific(g.items[0].speciesId)} · ${g.items[0].country || 'Unknown country'}\n${g.items[0].observedAt || 'Unknown date'} · Observation license: ${g.items[0].observationLicense || 'Unknown'}`;
          return (
            <g
              key={g.id}
              role="button"
              tabIndex={0}
              aria-label={label}
              className={marker}
              aria-pressed={multiple ? activeGroup?.id === g.id : active}
              onClick={() => selectGroup(g.id, g.items)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  selectGroup(g.id, g.items);
                }
              }}
            >
              {active && (
                <circle cx={g.x} cy={g.y} r={18 / scale} stroke="#81552b" fill="none" strokeWidth={2 / scale} />
              )}
              <circle
                cx={g.x}
                cy={g.y}
                r={(multiple ? 14 : active ? 10 : 8) / scale}
                fill={multiple ? '#315f45' : mapSpeciesColor(g.items[0].speciesId)}
                stroke="white"
                strokeWidth={1.5 / scale}
              />
              {multiple && (
                <text
                  x={g.x}
                  y={g.y}
                  dominantBaseline="central"
                  textAnchor="middle"
                  fontSize={13 / scale}
                  fontWeight={600}
                  fill="white"
                  pointerEvents="none"
                >
                  {g.items.length}
                </text>
              )}
              <title>{tooltip}</title>
            </g>
          );
        })}
      </svg>
      {activeGroup && activeGroup.items.length > 1 && (
        <section className={clusterPanel} aria-label="Cluster observations">
          <div
            style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between' }}
          >
            <strong>
              {activeGroup.items.length} observations · {mapSpeciesCounts(activeGroup.items).length} species in this
              cluster
            </strong>
            <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
              <button
                type="button"
                className={button}
                disabled={scale >= 8}
                onClick={() => {
                  setView(viewport(activeGroup.x, activeGroup.y, scale * 2));
                  setOpenCluster('');
                }}
              >
                Zoom into cluster
              </button>
              <button type="button" className={button} onClick={() => setOpenCluster('')}>
                Close cluster
              </button>
            </div>
          </div>
          <small>Choose a record below to update the map, Observation Trail and Specimen Stage.</small>
          <div className={clusterList}>
            {activeGroup.items.map((o) => (
              <button
                type="button"
                key={o.id}
                className={`${button} ${clusterRow}`}
                aria-pressed={o.id === selectedId}
                onClick={() => onSelect(o.id)}
              >
                <i aria-hidden="true" style={dot(mapSpeciesColor(o.speciesId))} />
                <span>
                  <i>{scientific(o.speciesId)}</i>
                  <br />
                  <small>
                    {o.country || 'Unknown country'} · {o.observedAt || 'Unknown date'} · {o.id}
                  </small>
                </span>
              </button>
            ))}
          </div>
        </section>
      )}
      {selected && (
        <div className={clusterPanel} aria-label="Selected map observation">
          <div className={keyItem}>
            <i aria-hidden="true" style={dot(mapSpeciesColor(selected.speciesId))} />
            <strong>
              <i>{scientific(selected.speciesId)}</i>
            </strong>
          </div>
          <div>
            <small>
              {selected.country || 'Unknown country'} · {selected.observedAt || 'Unknown date'} · {selected.id}
            </small>
          </div>
          <small>Selected observation · photo and source details in Specimen Stage.</small>
        </div>
      )}
      <label style={{ display: 'block', marginTop: 10, fontSize: 13, fontWeight: 600 }}>
        Select any matching observation
        <select
          className={button}
          style={{ width: '100%' }}
          value={selectedId}
          onChange={(e) => onSelect(e.target.value)}
        >
          {observations.map((o) => (
            <option key={o.id} value={o.id}>
              {scientific(o.speciesId)} · {o.country || 'Unknown region'} · {o.observedAt || 'Unknown date'} · {o.id}
            </option>
          ))}
        </select>
      </label>
      <small>
        Clusters group nearby sample records, not population density. Zoom in to separate nearby points; use the list
        for overlapping or off-screen records. Map: Natural Earth.
      </small>
    </div>
  );
}
