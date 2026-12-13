import React from 'react';
import { fireEvent, render, screen, within } from '@testing-library/react';
import type { PreviewObservation } from '../adapters/previewRows';
import { ObservationMap } from './ObservationMap';
import { mapSpeciesColor } from '../utils/mapPresentation';

const rose: PreviewObservation = {
  id: 'a',
  speciesId: 'rosa-canina',
  latitude: 46,
  longitude: 1,
  country: 'France',
  continent: 'Europe',
  biome: 'Forest',
  observedAt: '2026-11-01',
  photoUrl: '',
  photoLicense: 'CC0',
  photoAttribution: '',
  observer: '',
  observationLicense: 'CC0',
  sourceUrl: '',
  photoSourceUrl: '',
  ecoregion: '',
};
const tulip = { ...rose, id: 'b', speciesId: 'tulipa-gesneriana' };
const lotus = { ...rose, id: 'c', speciesId: 'lotus-nucifera', longitude: 110 };
const scientific = (id: string) => id;
const props = { observations: [rose, tulip, lotus], scientific, selectedId: rose.id };

describe('Observation map interactions', () => {
  it('renders a clear legend, a stable species marker and all three selectable records', () => {
    render(<ObservationMap {...props} onSelect={jest.fn()} />);
    expect(screen.getByText('Number = observations in a cluster')).toBeInTheDocument();
    expect(screen.getByText('3 observations · 3 species')).toBeInTheDocument();
    const single = screen.getByRole('button', { name: 'Select lotus-nucifera' });
    expect(single.querySelector('circle')).toHaveAttribute('fill', mapSpeciesColor(lotus.speciesId));
    expect(screen.getByRole('combobox').querySelectorAll('option')).toHaveLength(3);
  });
  it('opens a cluster by keyboard and selects an exact record without changing the map data', () => {
    const select = jest.fn();
    const view = render(<ObservationMap {...props} onSelect={select} />);
    fireEvent.keyDown(screen.getByRole('button', { name: '2 nearby observations' }), { key: 'Enter' });
    const panel = screen.getByRole('region', { name: 'Cluster observations' });
    expect(within(panel).getByText('2 observations · 2 species in this cluster')).toBeInTheDocument();
    fireEvent.click(within(panel).getByRole('button', { name: /tulipa-gesneriana/ }));
    expect(select).toHaveBeenCalledWith('b');
    view.rerender(<ObservationMap {...props} selectedId="b" onSelect={select} />);
    expect(within(panel).getByRole('button', { name: /tulipa-gesneriana/ })).toHaveAttribute('aria-pressed', 'true');
    expect(
      within(screen.getByLabelText('Selected map observation')).getByText('tulipa-gesneriana')
    ).toBeInTheDocument();
    fireEvent.click(within(panel).getByRole('button', { name: 'Close cluster' }));
    expect(screen.queryByRole('region', { name: 'Cluster observations' })).not.toBeInTheDocument();
  });
  it('preserves the selection contract when zooming, resetting and using the full list', () => {
    const select = jest.fn();
    render(<ObservationMap {...props} onSelect={select} />);
    fireEvent.click(screen.getByRole('button', { name: '2 nearby observations' }));
    fireEvent.click(screen.getByRole('button', { name: 'Zoom into cluster' }));
    expect(screen.getByText('2×')).toBeInTheDocument();
    expect(screen.queryByRole('region', { name: 'Cluster observations' })).not.toBeInTheDocument();
    expect(select).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Reset map' }));
    fireEvent.keyDown(screen.getByRole('button', { name: 'Select lotus-nucifera' }), { key: ' ' });
    expect(select).toHaveBeenLastCalledWith('c');
    fireEvent.change(screen.getByRole('combobox'), { target: { value: 'b' } });
    expect(select).toHaveBeenLastCalledWith('b');
  });
  it('removes an obsolete cluster when the filter excludes its records', () => {
    const select = jest.fn();
    const view = render(<ObservationMap {...props} onSelect={select} />);
    fireEvent.click(screen.getByRole('button', { name: '2 nearby observations' }));
    view.rerender(<ObservationMap {...props} observations={[lotus]} selectedId="c" onSelect={select} />);
    expect(screen.queryByRole('region', { name: 'Cluster observations' })).not.toBeInTheDocument();
    expect(screen.getByRole('combobox').querySelectorAll('option')).toHaveLength(1);
    expect(select).not.toHaveBeenCalled();
  });
});
