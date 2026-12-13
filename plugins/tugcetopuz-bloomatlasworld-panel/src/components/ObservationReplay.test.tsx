/** @jest-environment-options {"url":"http://localhost:3500/d/bloomatlas-world-preview"} */
import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { ObservationReplay } from './ObservationReplay';

class TestSocket {
  static sockets: TestSocket[] = [];
  onopen: (() => void) | null = null;
  onmessage: ((event: { data: string }) => void) | null = null;
  onerror: (() => void) | null = null;
  onclose: (() => void) | null = null;
  closed = false;
  constructor(readonly url: string) {
    TestSocket.sockets.push(this);
  }
  close() {
    this.closed = true;
  }
  emit(value: unknown) {
    this.onmessage?.({ data: JSON.stringify(value) });
  }
}

describe('Observation Replay lifecycle', () => {
  const original = global.WebSocket;
  beforeEach(() => {
    TestSocket.sockets = [];
    global.WebSocket = TestSocket as unknown as typeof WebSocket;
  });
  afterEach(() => {
    global.WebSocket = original;
  });

  it('pauses, resumes at the accepted offset, completes and resets', () => {
    const select = jest.fn();
    render(<ObservationReplay ids={['a', 'b']} onSelect={select} />);
    fireEvent.click(screen.getByRole('button', { name: 'Play' }));
    const first = TestSocket.sockets[0];
    expect(new URL(first.url).origin).toBe('ws://localhost:18184');
    act(() => first.emit({ type: 'observation', id: 'a', sequence: 1, total: 2 }));
    expect(select).toHaveBeenCalledWith('a');
    fireEvent.click(screen.getByRole('button', { name: 'Pause' }));
    expect(first.closed).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Resume' }));
    const second = TestSocket.sockets[1];
    expect(new URL(second.url).searchParams.get('offset')).toBe('1');
    act(() => second.emit({ type: 'observation', id: 'b', sequence: 2, total: 2 }));
    act(() => second.emit({ type: 'complete', total: 2 }));
    expect(screen.getByRole('status').textContent).toContain('Replay complete');
    expect(second.closed).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Reset' }));
    expect(screen.getByRole('progressbar').getAttribute('value')).toBe('0');
  });

  it('closes the connection on unmount and rejects an invalid event', () => {
    const select = jest.fn();
    const view = render(<ObservationReplay ids={['a']} onSelect={select} />);
    fireEvent.click(screen.getByRole('button', { name: 'Play' }));
    act(() => TestSocket.sockets[0].emit({ type: 'observation', id: 'other', sequence: 1, total: 1 }));
    expect(TestSocket.sockets[0].closed).toBe(true);
    expect(select).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Play' }));
    view.unmount();
    expect(TestSocket.sockets[1].closed).toBe(true);
  });
});
