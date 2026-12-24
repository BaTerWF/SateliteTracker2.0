import { Canvas } from '@react-three/fiber';
import { OrbitControls, Stars } from '@react-three/drei';
import Earth from './Earth';
import SatelliteInstances from './SatelliteInstances';
import OrbitPath from './OrbitPath';
import RadioZone, { SurfaceZone } from './RadioZone';

export default function Scene({ satellites, textures, zone, footprint, selectedId, orbitPoints, onSatelliteClick }) {
  return (
    <Canvas
      camera={{ position: [3, 2, 3], fov: 45 }}
      style={{ width: '100vw', height: '100vh' }}
    >
      <ambientLight intensity={0.3} />
      <directionalLight position={[5, 3, 5]} intensity={1} />
      <pointLight position={[-5, -3, -5]} intensity={0.5} />
      <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />
      
      <Earth textures={textures} />

      {zone && <RadioZone zone={zone} />}
      {footprint && <SurfaceZone zone={footprint} showCone color="#ff9b36" />}
      {orbitPoints && <OrbitPath orbitPoints={orbitPoints} />}
      <SatelliteInstances satellites={satellites} selectedId={selectedId} onSatelliteClick={onSatelliteClick} />

      <OrbitControls
        enableZoom={true}
        enablePan={true}
        enableRotate={true}
        minDistance={2}
        maxDistance={10}
      />
    </Canvas>
  );
}