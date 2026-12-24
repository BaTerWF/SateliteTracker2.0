export const STORAGE_KEY = 'satellite-layers-v1';
export const defaults = () => ({ selected: [], favorites: [], grouping: 'purpose', settings: { markers: true }, presets: [] });
export function loadState(storage) {
  try {
    const value = JSON.parse(storage.getItem(STORAGE_KEY));
    if (!value || value.version !== 1) return defaults();
    const ids = v => Array.isArray(v) ? [...new Set(v.filter(x => typeof x === 'string'))] : [];
    return { selected: ids(value.selected), favorites: ids(value.favorites), grouping: 'purpose', settings: { markers: value.settings?.markers !== false }, presets: Array.isArray(value.presets) ? value.presets.filter(p => p && typeof p.name === 'string').map(p => ({ name: p.name, ids: ids(p.ids) })) : [] };
  } catch { return defaults(); }
}
export function saveState(storage, state) { try { storage.setItem(STORAGE_KEY, JSON.stringify({ version: 1, ...state })); } catch { /* storage may be unavailable */ } }
export function groupFor(sat) {
  const n = sat.name.toUpperCase();
  if (n.includes('STARLINK')) return ['Спутниковый интернет', 'Starlink'];
  if (n.includes('ONEWEB')) return ['Спутниковый интернет', 'OneWeb'];
  if (n.startsWith('KUIPER')) return ['Спутниковый интернет', 'Kuiper'];
  if (n.startsWith('QIANFAN')) return ['Спутниковый интернет', 'Qianfan'];
  if (n.startsWith('HULIANWANG')) return ['Спутниковый интернет', 'Hulianwang'];
  if (/GPS|NAVSTAR/.test(n)) return ['Навигационные системы', 'GPS'];
  if (/GLONASS|ГЛОНАСС/.test(n)) return ['Навигационные системы', 'ГЛОНАСС'];
  if (/GALILEO/.test(n)) return ['Навигационные системы', 'Galileo'];
  if (/BEIDOU|BEI DOU/.test(n)) return ['Навигационные системы', 'BeiDou'];
  if (/^ISS\b|^CSS\b|^ZARYA\b|TIANGONG/.test(n)) return ['Орбитальные станции'];
  const series = n.match(/^(IRIDIUM|GLOBALSTAR|INTELSAT|EUTELSAT|GONETS|O3B)\b/);
  if (series) return ['Связь', series[1]];
  const imaging = n.match(/^(FLOCK|ICEYE|JILIN|GAOFEN|LANDSAT|SENTINEL|NUSAT)\b/);
  if (imaging) return ['Наблюдение Земли', imaging[1]];
  const weather = n.match(/^(NOAA|METOP|METEOR|GOES|METEOSAT|FENGYUN)\b/);
  if (weather) return ['Метеорология', weather[1]];
  return ['Другие'];
}
export function makeGroups(satellites, query = '', allowed = null) {
  const search = query.trim().toLocaleLowerCase();
  const groups = new Map(), seen = new Set();
  for (const sat of satellites) {
    if (seen.has(sat.norad_id) || (allowed && !allowed.has(sat.norad_id))) continue;
    seen.add(sat.norad_id);
    const path = groupFor(sat);
    if (search && ![...path, sat.name, sat.norad_id, sat.intl_designator]
      .some(value => value?.toLocaleLowerCase().includes(search))) continue;
    let map = groups;
    for (const name of path) {
      if (!map.has(name)) map.set(name, { name, satellites: [], children: new Map() });
      const node = map.get(name); node.satellites.push(sat); map = node.children;
    }
  }
  // Keep the catch-all category at the bottom.
  if (groups.has('Другие')) {
    const other = groups.get('Другие');
    groups.delete('Другие');
    groups.set('Другие', other);
  }
  return groups;
}
export function toggleIds(selection, ids, checked) {
  const next = new Set(selection); ids.forEach(id => checked ? next.add(id) : next.delete(id)); return next;
}
