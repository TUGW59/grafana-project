import React, { useEffect, useState } from 'react';
import { localSocketUrl } from '../utils/replayProtocol';

type Feed = {
  status: 'connecting' | 'live' | 'stale' | 'offline';
  total: number;
  lastSuccessfulFetch: string | null;
};

const initial: Feed = { status: 'connecting', total: 0, lastSuccessfulFetch: null };

export function LiveObservations({ apiPort }: { apiPort: number }) {
  const [feed, setFeed] = useState(initial);
  useEffect(() => {
    const url = localSocketUrl(window.location.host, apiPort, '/v1/live');
    let socket: WebSocket | undefined;
    let retry: ReturnType<typeof setTimeout>;
    let watchdog: ReturnType<typeof setTimeout>;
    let disposed = false;
    let delay = 2000;
    const offline = () => setFeed((previous) => ({ ...previous, status: 'offline' }));
    const connect = () => {
      if (disposed || !url) {
        return;
      }
      setFeed((previous) => ({ ...previous, status: 'connecting' }));
      socket = new WebSocket(url);
      const current = socket;
      const waitForStatus = () => {
        clearTimeout(watchdog);
        watchdog = setTimeout(() => current.close(), 150_000);
      };
      waitForStatus();
      current.onmessage = ({ data }) => {
        if (disposed || socket !== current || typeof data !== 'string' || data.length > 24_000) {
          return;
        }
        try {
          const message = JSON.parse(data);
          if (
            message?.type !== 'live-status' ||
            message.provider !== 'iNaturalist' ||
            !['connecting', 'live', 'stale'].includes(message.status) ||
            !Number.isSafeInteger(message.total) ||
            message.total < 0 ||
            (message.lastSuccessfulFetch !== null &&
              (typeof message.lastSuccessfulFetch !== 'string' ||
                !Number.isFinite(Date.parse(message.lastSuccessfulFetch))))
          ) {
            return;
          }
          setFeed({ status: message.status, total: message.total, lastSuccessfulFetch: message.lastSuccessfulFetch });
          delay = 2000;
          waitForStatus();
        } catch {
          current.close();
        }
      };
      current.onerror = () => current.close();
      current.onclose = () => {
        if (disposed) {
          return;
        }
        clearTimeout(watchdog);
        offline();
        retry = setTimeout(connect, delay);
        delay = Math.min(30_000, delay * 2);
      };
    };
    if (url) {
      connect();
    } else {
      offline();
    }
    return () => {
      disposed = true;
      clearTimeout(retry);
      clearTimeout(watchdog);
      socket?.close();
    };
  }, [apiPort]);

  return (
    <section aria-label="Live observations">
      <h2>Live iNaturalist activity</h2>
      <p role="status">
        {feed.status} · {feed.total} new or updated public observations since the provider baseline
      </p>
      {feed.lastSuccessfulFetch && (
        <p>
          Last successful poll{' '}
          <time dateTime={feed.lastSuccessfulFetch}>{new Date(feed.lastSuccessfulFetch).toLocaleString()}</time>
        </p>
      )}
      <p>Activity covers eligible iNaturalist observations for atlas species.</p>
    </section>
  );
}
