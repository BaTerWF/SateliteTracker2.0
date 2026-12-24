import { Vector3 } from 'three';
import { EARTH_RADIUS_KM as R, llaToThree } from './coordinates.js';
import { groupFor } from './layers.js';

export function isImagingSatellite(satellite) {
  return Boolean(satellite && groupFor(satellite)[0] === 'Наблюдение Земли');
}

// Intersect a circular nadir-facing cone with the spherical Earth.
// Beyond the limb, the horizon bounds the visible surface.
export function cameraFootprint(satellite, fieldOfView) {
  if (!isImagingSatellite(satellite)) return null;
  const { latitude, longitude, altitude } = satellite;
  if (![latitude, longitude, altitude, fieldOfView].every(Number.isFinite)
    || altitude <= 0 || fieldOfView <= 0 || fieldOfView > 180) return null;

  const halfAngle = fieldOfView * Math.PI / 360;
  const ratio = R / (R + altitude);
  const horizonLimited = halfAngle >= Math.asin(ratio);
  const angle = horizonLimited
    ? Math.acos(ratio)
    : Math.asin(Math.sin(halfAngle) / ratio) - halfAngle;
  const position = new Vector3(...llaToThree(latitude, longitude, altitude));
  return { angle, radiusKm: R * angle, horizonLimited, axis: position.clone().normalize(), position };
}
