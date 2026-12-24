import { useMemo, useState, useEffect, useCallback } from 'react';
import { satellitesAPI } from '../api/satellites';
import { usePolling } from './usePolling';

export function useSatellites(selectedIds) {
  const [catalog, setCatalog] = useState([]);
  const [positions, setPositions] = useState(new Map());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stale, setStale] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    async function loadCatalog() {
      try {
        const all = [];
        let page;
        do {
          page = await satellitesAPI.getAll(signal, all.length, 1000);
          all.push(...page);
        } while (page.length === 1000 && !signal.aborted);
        if (!signal.aborted) {
          setCatalog([...new Map(all.map(s => [s.norad_id, s])).values()]);
          setLoading(false);
        }
      } catch (err) {
        if (!signal.aborted) { setError(err.message); setLoading(false); }
      }
    }
    loadCatalog();
    return () => controller.abort();
  }, []);

  useEffect(() => {
    setStale(false);
    if (!catalog.length || !selectedIds.size) {
      setPositions(new Map());
      return;
    }
    const base = new URL(import.meta.env.VITE_API_URL || 'http://localhost:8000', window.location.href);
    base.protocol = base.protocol === 'https:' ? 'wss:' : 'ws:';
    base.pathname = '/api/v1/positions/stream';
    base.search = '';
    base.hash = '';
    const apiKey = import.meta.env.VITE_API_KEY || '';
    const ids = catalog.filter(s => selectedIds.has(s.norad_id)).map(s => s.norad_id);
    if (!ids.length) return undefined;
    let socket;
    let timer;
    let retry = 1000;
    let stopped = false;
    let pending = new Map();

    function connect() {
      socket = new WebSocket(base.href);
      socket.onopen = () => {
        socket.send(JSON.stringify({ api_key: apiKey, norad_ids: ids }));
      };
      socket.onmessage = event => {
        if (stopped) return;
        try {
          const data = JSON.parse(event.data);
          if (!Array.isArray(data.positions) || !Array.isArray(data.norad_ids)) throw new Error('Invalid response');
          data.positions.forEach(p => pending.set(p.norad_id, {
            latitude: p.latitude, longitude: p.longitude,
            altitude: p.altitude_km, velocity: p.speed_kmh,
          }));
          if (data.final_chunk) {
            setPositions(pending);
            pending = new Map();
            retry = 1000;
            setLoading(false);
            setStale(false);
          }
        } catch {
          socket.close();
        }
      };
      socket.onclose = () => {
        if (stopped) return;
        pending = new Map();
        setLoading(false);
        setStale(true);
        timer = setTimeout(connect, retry);
        retry = Math.min(retry * 2, 30000);
      };
      socket.onerror = () => socket.close();
    }
    connect();
    return () => {
      stopped = true;
      clearTimeout(timer);
      socket?.close();
    };
  }, [catalog, selectedIds]);

  const satellites = useMemo(() => catalog
    .filter(sat => selectedIds.has(sat.norad_id) && positions.has(sat.norad_id))
    .map(sat => ({ ...sat, ...positions.get(sat.norad_id) })),
  [catalog, selectedIds, positions]);
  return { catalog, satellites, loading, error, stale };
}

export function useSelectedOrbit(id) {
  const [orbit, setOrbit] = useState(null);
  const refresh = useCallback(async signal => {
    try {
      const data = await satellitesAPI.getOrbit(id, signal);
      if (!signal.aborted) setOrbit({ id, points: data.points });
    } catch {
      if (!signal.aborted) setOrbit(null);
    }
  }, [id]);

  usePolling(refresh, 60000, Boolean(id));
  return orbit?.id === id ? orbit?.points : null;
}
