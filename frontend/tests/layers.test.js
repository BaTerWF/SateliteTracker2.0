import { test } from 'node:test';
import assert from 'node:assert/strict';
import { defaults, groupFor, makeGroups, toggleIds, loadState, saveState } from '../src/utils/layers.js';

test('grouping uses available names and deduplicates NORAD IDs', () => {
  const sats = [{ norad_id: '1', name: 'STARLINK-1' }, { norad_id: '1', name: 'STARLINK-1' }, { norad_id: '2', name: 'GPS BIIR' }, { norad_id: '3', name: 'Unknown' }];
  const groups = makeGroups(sats);
  assert.equal(groups.get('Спутниковый интернет').satellites.length, 1);
  assert.deepEqual(groupFor(sats[1]), ['Спутниковый интернет', 'Starlink']);
  assert.equal(groups.get('Навигационные системы').children.get('GPS').satellites.length, 1);
  assert.equal(groups.get('Другие').satellites.length, 1);
});
test('group selection allows individual exclusions without mutating original', () => {
  const original = new Set(['9']);
  const group = toggleIds(original, ['1', '2'], true);
  assert.deepEqual([...toggleIds(group, ['2'], false)], ['9', '1']);
  assert.deepEqual([...original], ['9']);
});
test('versioned storage restores selection, favorites and presets and rejects bad data', () => {
  let value = null; const storage = { getItem: () => value, setItem: (_, v) => { value = v; } };
  assert.deepEqual(loadState(storage), defaults());
  const state = { ...defaults(), selected: ['1'], favorites: ['2'], presets: [{ name: 'Погода', ids: ['1'] }] };
  saveState(storage, state); assert.deepEqual(loadState(storage), state);
  value = '{bad'; assert.deepEqual(loadState(storage), defaults());
  value = JSON.stringify({ version: 2, selected: ['1'] }); assert.deepEqual(loadState(storage), defaults());
});

test('search by subgroup limits the parent checkbox to matching IDs', () => {
  const sats = [
    { norad_id: '123', name: 'NAVSTAR 1' },
    { norad_id: '456', name: 'COSMOS 2433 [GLONASS-M]' },
  ];
  const groups = makeGroups(sats, ' gps ');
  assert.deepEqual(groups.get('Навигационные системы').satellites, [sats[0]]);
  assert.equal(makeGroups(sats, '456', new Set(['123'])).size, 0);
  assert.equal(makeGroups(sats, '456').size, 1);
});

test('selection starts empty and clearing the last group hides everything', () => {
  const initial = new Set(defaults().selected);
  assert.equal(initial.size, 0);
  const selected = toggleIds(initial, ['1', '2'], true);
  assert.deepEqual(toggleIds(selected, ['1', '2'], false), initial);
  assert.deepEqual(groupFor({ name: 'CSS (TIANHE)' }), ['Орбитальные станции']);
  assert.deepEqual(groupFor({ name: 'KUIPER-001' }), ['Спутниковый интернет', 'Kuiper']);
});
