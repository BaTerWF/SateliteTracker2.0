import { Vector3 } from 'three';
import { EARTH_RADIUS_KM as R, llaToThree } from './coordinates.js';

const radians = Math.PI / 180;

function coordinate(text, limit) {
  const value = text.trim().replace(',', '.');
  if (!/^[+-]?(?:\d+\.?\d*|\.\d+)$/.test(value) || Math.abs(Number(value)) > limit) return null;
  return Number(value);
}

// Spherical Earth, observer at sea level. The central angle spans the
// subsatellite point and the point where elevation equals the threshold.
export function radioVisibility(satellite, settings) {
  if (!satellite || !settings.enabled) return null;
  const { latitude, longitude, altitude } = satellite;
  if (![latitude, longitude, altitude].every(Number.isFinite) || altitude <= 0) return null;
  const minimum = settings.minimum * radians;
  const angle = Math.acos(R * Math.cos(minimum) / (R + altitude)) - minimum;
  const position = new Vector3(...llaToThree(latitude, longitude, altitude));
  const axis = position.clone().normalize();
  const zone = { angle, radiusKm: R * angle, axis, position };

  const lat = coordinate(settings.latitude, 90);
  const lon = coordinate(settings.longitude, 180);
  if (lat === null || lon === null) return zone;
  const point = new Vector3(...llaToThree(lat, lon, 0));
  const up = point.clone().normalize();
  const separation = Math.atan2(up.clone().cross(axis).length(), up.dot(axis));
  const horizontal = (R + altitude) * Math.sin(separation);
  const vertical = (R + altitude) * Math.cos(separation) - R;
  zone.observer = {
    point,
    visible: separation <= angle + 1e-12,
    elevation: Math.atan2(vertical, horizontal) / radians,
    rangeKm: Math.hypot(horizontal, vertical),
  };
  return zone;
}
