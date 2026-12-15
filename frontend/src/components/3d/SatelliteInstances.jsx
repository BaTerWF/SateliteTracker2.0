import { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { llaToThree } from '../../utils/coordinates';

export default function SatelliteInstances({ satellites, selectedId, onSatelliteClick }) {
  const mesh = useRef();
  const visible = useMemo(() => satellites.filter(s => Number.isFinite(s.latitude) && Number.isFinite(s.longitude) && Number.isFinite(s.altitude)), [satellites]);
  useLayoutEffect(() => {
    if (!mesh.current) return;
    const transform = new THREE.Object3D();
    const color = new THREE.Color();
    visible.forEach((satellite, index) => {
      transform.position.fromArray(llaToThree(satellite.latitude, satellite.longitude, satellite.altitude));
      transform.updateMatrix();
      mesh.current.setMatrixAt(index, transform.matrix);
      color.set(satellite.norad_id === selectedId ? '#ff0000' : '#ff6600');
      mesh.current.setColorAt(index, color);
    });
    mesh.current.instanceMatrix.needsUpdate = true;
    if (mesh.current.instanceColor) mesh.current.instanceColor.needsUpdate = true;
    mesh.current.computeBoundingSphere();
  }, [visible, selectedId]);
  if (!visible.length) return null;
  return <instancedMesh key={visible.length} ref={mesh} args={[null, null, visible.length]}
    onClick={event => { event.stopPropagation(); if (visible[event.instanceId]) onSatelliteClick(visible[event.instanceId]); }}>
    <sphereGeometry args={[0.0225, 8, 8]} />
    <meshStandardMaterial metalness={0.8} roughness={0.2} />
  </instancedMesh>;
}
