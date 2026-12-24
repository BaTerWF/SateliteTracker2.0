import { Quaternion, Vector3 } from 'three';
import { Line } from '@react-three/drei';
import { EARTH_RADIUS_KM, SCALE } from '../../utils/coordinates';

// Offset the overlay slightly to avoid depth conflicts with the globe.

const north = new Vector3(0, 1, 0);

export function SurfaceZone({ zone, color, showCone = false }) {
  const { axis, angle, position } = zone;
  const radius = EARTH_RADIUS_KM * SCALE * (showCone ? 1.002 : 1.001);
  const rotation = new Quaternion().setFromUnitVectors(north, axis);
  const rim = radius * Math.sin(angle);
  const height = radius * Math.cos(angle);
  const coneHeight = position.length() - height;
  return (
    <group quaternion={rotation}>
      <mesh renderOrder={showCone ? 2 : 1}>
        <sphereGeometry args={[radius, 160, 48, 0, 2 * Math.PI, 0, angle]} />
        <meshBasicMaterial color={color} transparent opacity={showCone ? 0.55 : 0.22} depthWrite={false} />
      </mesh>
      <mesh position={[0, height, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[rim, Math.min(0.003, rim / 5), 6, 192]} />
        <meshBasicMaterial color={color} />
      </mesh>
      {showCone && coneHeight > 0 && (
        <mesh position={[0, height + coneHeight / 2, 0]} renderOrder={3}>
          <coneGeometry args={[rim, coneHeight, 96, 1, true]} />
          <meshBasicMaterial color={color} transparent opacity={0.2} depthWrite={false} />
        </mesh>
      )}
    </group>
  );
}

export default function RadioZone({ zone }) {
  const { observer, position } = zone;
  return <>
    <SurfaceZone zone={zone} color="#50ffdc" />
    {observer && <>
      <mesh position={observer.point}>
        <sphereGeometry args={[0.018, 16, 12]} />
        <meshBasicMaterial color={observer.visible ? '#62ff96' : '#ffc164'} />
      </mesh>
      {observer.visible && <Line points={[observer.point, position]} color="#62ff96" lineWidth={2} />}
    </>}
  </>;
}
