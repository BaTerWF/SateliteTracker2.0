import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cameraFootprint } from '../src/utils/cameraFootprint.js';
import { EARTH_RADIUS_KM as R } from '../src/utils/coordinates.js';

const sat = { name: 'LANDSAT 9', latitude: 0, longitude: 0, altitude: 500 };

test('camera edge is half the configured full angle from nadir', () => {
  const { angle, radiusKm } = cameraFootprint(sat, 10);
  const offNadir = Math.atan2(R * Math.sin(angle), R + sat.altitude - R * Math.cos(angle));
  assert.ok(Math.abs(offNadir - 5 * Math.PI / 180) < 1e-10);
  assert.ok(radiusKm > 43 && radiusKm < 44);
  assert.ok(cameraFootprint({ ...sat, altitude: 700 }, 10).radiusKm > radiusKm);
});

test('wide field stops at the horizon', () => {
  const zone = cameraFootprint({ ...sat, altitude: R }, 120);
  assert.ok(zone.horizonLimited);
  assert.ok(Math.abs(zone.angle - Math.PI / 3) < 1e-10);
});

test('no footprint for unrelated satellites or invalid data', () => {
  assert.equal(cameraFootprint({ ...sat, name: 'STARLINK-1' }, 10), null);
  assert.equal(cameraFootprint({ ...sat, altitude: -1 }, 10), null);
  for (const value of [0, NaN, 181]) assert.equal(cameraFootprint(sat, value), null);
});
