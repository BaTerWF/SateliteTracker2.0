import { test } from 'node:test';
import assert from 'node:assert/strict';
import { radioVisibility } from '../src/utils/radioVisibility.js';

const sat = { latitude: 0, longitude: 0, altitude: 6371 };
const settings = { enabled: true, minimum: 0, latitude: '0', longitude: '0' };

test('overhead range equals altitude, elevation is 90 degrees', () => {
  const { observer } = radioVisibility(sat, settings);
  assert.equal(observer.rangeKm, sat.altitude);
  assert.equal(observer.elevation, 90);
  assert.ok(observer.visible);
});

test('at twice Earth radius the horizon is 60 degrees away', () => {
  const edge = { ...settings, longitude: '60' };
  const zone = radioVisibility(sat, edge);
  assert.ok(Math.abs(zone.angle - Math.PI / 3) < 1e-10);
  assert.ok(Math.abs(zone.observer.elevation) < 1e-10);
  assert.ok(zone.observer.visible);
  assert.ok(!radioVisibility(sat, { ...edge, longitude: '60,1' }).observer.visible);
  const raised = radioVisibility(sat, { ...edge, minimum: 10 });
  assert.ok(raised.angle < zone.angle && !raised.observer.visible);
});

test('visibility across the antimeridian and handling invalid inputs', () => {
  const zone = radioVisibility({ ...sat, longitude: 179 }, { ...settings, longitude: '-179' });
  assert.ok(zone.observer.visible);
  for (const latitude of ['', '-91', 'abc']) {
    assert.equal(radioVisibility(sat, { ...settings, latitude }).observer, undefined);
  }
  assert.equal(radioVisibility(null, settings), null);
  assert.equal(radioVisibility(sat, { ...settings, enabled: false }), null);
});
