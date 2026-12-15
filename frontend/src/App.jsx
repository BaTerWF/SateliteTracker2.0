import * as THREE from 'three';
import { useState, useEffect, useRef } from 'react';
import Scene from './components/3d/Scene';
import Sidebar from './components/ui/Sidebar';
import SatelliteInfo from './components/ui/SatelliteInfo';
import Loader from './components/ui/Loader';
import { useSatellites, useSelectedOrbit } from './hooks/useSatellites';
import './App.css';

function App() {
  const { satellites, loading, error, stale } = useSatellites();
  const [selectedId, setSelectedId] = useState(null);
  const selectedSatellite = satellites.find(sat => sat.norad_id === selectedId);
  const orbitPoints = useSelectedOrbit(selectedId);
  const [textures, setTextures] = useState({});
  const texturesLoaded = useRef(false);

  // Load Earth textures
  useEffect(() => {
    const loadTextures = async () => {
      try {
        const textureLoader = new THREE.TextureLoader();

        const [colorMap, bumpMap, specularMap] = await Promise.all([
          textureLoader.loadAsync('/textures/8k_earth_daymap.jpg'),
          textureLoader.loadAsync('/textures/8k_earth_normal_map.jpeg'),
          textureLoader.loadAsync('/textures/8k_earth_specular_map.jpeg'),
        ]);

        setTextures({
          color: colorMap,
          bump: bumpMap,
          specular: specularMap,
        });

        texturesLoaded.current = true;
      } catch (err) {
        console.warn('Failed to load Earth textures, using default materials:', err);
        texturesLoaded.current = true; // Continue without textures
      }
    };

    loadTextures();
  }, []);

  const handleSatelliteClick = satellite => setSelectedId(satellite.norad_id);
  const handleCloseInfo = () => setSelectedId(null);

  if (loading && !texturesLoaded.current) {
    return <Loader message="Loading Earth textures..." />;
  }

  if (error) {
    return (
      <div className="error-container">
        <h2>Error loading satellites</h2>
        <p>{error}</p>
        <button onClick={() => window.location.reload()}>Retry</button>
      </div>
    );
  }

  return (
    <div className="app">
      {/* 3D Scene */}
      <Scene
        satellites={satellites}
        selectedId={selectedId}
        orbitPoints={orbitPoints}
        textures={textures}
        onSatelliteClick={handleSatelliteClick}
      />

      {/* UI Overlay */}
      <Sidebar
        satellites={satellites}
        onSatelliteSelect={handleSatelliteClick}
      />

      {/* Satellite Info Panel */}
      {selectedSatellite && (
        <SatelliteInfo
          satellite={selectedSatellite}
          onClose={handleCloseInfo}
        />
      )}

      {stale && <div className="loading-indicator">Position updates interrupted. Retrying…</div>}
      {loading && (
        <div className="loading-indicator">Loading satellite data...</div>
      )}
    </div>
  );
}

export default App;
