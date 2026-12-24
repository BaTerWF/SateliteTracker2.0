import * as THREE from 'three';
import { useState, useEffect, useRef } from 'react';
import { cameraFootprint, isImagingSatellite } from './utils/cameraFootprint';
import { radioVisibility } from './utils/radioVisibility';
import Scene from './components/3d/Scene';
import Sidebar from './components/ui/Sidebar';
import SatelliteInfo from './components/ui/SatelliteInfo';
import Loader from './components/ui/Loader';
import { useSatellites, useSelectedOrbit } from './hooks/useSatellites';
import './App.css';
import { loadState, saveState } from './utils/layers';

function App() {
  const [stored, setStored] = useState(() => loadState(window.localStorage));
  const [applied, setApplied] = useState(() => new Set(stored.selected));
  const [favorites, setFavorites] = useState(() => new Set(stored.favorites));
  const { catalog, satellites, loading, error, stale } = useSatellites(applied);
  useEffect(() => {
    saveState(window.localStorage, { ...stored, selected: [...applied], favorites: [...favorites] });
  }, [stored, applied, favorites]);

  useEffect(() => {
    if (loading || error) return;
    const available = new Set(catalog.map(s => s.norad_id));
    setApplied(old => {
      const next = new Set([...old].filter(id => available.has(id)));
      return next.size === old.size ? old : next;
    });
  }, [loading, error, catalog]);

  const [selectedId, setSelectedId] = useState(null);
  const selectedSatellite = stored.settings.markers && satellites.find(sat => sat.norad_id === selectedId);
  const [radio, setRadio] = useState({ enabled: false, minimum: 0, latitude: '', longitude: '' });
  const zone = radioVisibility(selectedSatellite, radio);
  const [cameras, setCameras] = useState({});
  const camera = isImagingSatellite(selectedSatellite)
    ? cameras[selectedId] ?? { enabled: false, fieldOfView: 10 }
    : null;
  const footprint = camera?.enabled ? cameraFootprint(selectedSatellite, camera.fieldOfView) : null;
  const orbitPoints = useSelectedOrbit(selectedSatellite ? selectedId : null);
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
        satellites={stored.settings.markers ? satellites : []}
        selectedId={selectedId}
        orbitPoints={orbitPoints}
        zone={zone}
        footprint={footprint}
        textures={textures}
        onSatelliteClick={handleSatelliteClick}
      />

      {/* UI Overlay */}
      <Sidebar
        satellites={catalog}
        applied={applied} favorites={favorites} setFavorites={setFavorites}
        settings={stored.settings} setSettings={settings => setStored(old => ({ ...old, settings }))}
        presets={stored.presets} setPresets={presets => setStored(old => ({ ...old, presets }))}
        onApply={ids => {
          if (!ids.has(selectedId)) setSelectedId(null);
          setApplied(new Set(ids));
        }} loading={loading}
      />

      {/* Satellite Info Panel */}
      {selectedSatellite && (
        <SatelliteInfo
          satellite={selectedSatellite}
          camera={camera}
          setCamera={settings => setCameras(old => ({ ...old, [selectedId]: settings }))}
          footprint={footprint}
          radio={radio}
          setRadio={setRadio}
          zone={zone}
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
