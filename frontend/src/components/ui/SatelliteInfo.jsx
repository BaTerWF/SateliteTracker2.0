import CameraCoverage from './CameraCoverage';
import RadioVisibility from './RadioVisibility';
import './SatelliteInfo.css';

export default function SatelliteInfo({ satellite, onClose, radio, setRadio, zone, camera, setCamera, footprint }) {
  if (!satellite) return null;

  return (
    <div className="satellite-info">
      <button className="close-btn" onClick={onClose}>
        ×
      </button>

      <h2 className="satellite-name">{satellite.name}</h2>

      <div className="satellite-details">
        <div className="detail-row">
          <span className="label">NORAD ID:</span>
          <span className="value">{satellite.norad_id}</span>
        </div>

        {satellite.latitude === undefined ? <p>Положение неизвестно</p> : <>
        <div className="detail-row">
          <span className="label">Широта</span>
          <span className="value">{satellite.latitude?.toFixed(4)}°</span>
        </div>

        <div className="detail-row">
          <span className="label">Долгота</span>
          <span className="value">{satellite.longitude?.toFixed(4)}°</span>
        </div>

        <div className="detail-row">
          <span className="label">Высота</span>
          <span className="value">{satellite.altitude?.toFixed(2)} км</span>
        </div>

        {satellite.velocity && (
          <div className="detail-row">
            <span className="label">Скорость</span>
            <span className="value">{satellite.velocity.toFixed(2)} км/ч</span>
          </div>
        )}

        </>}

        {satellite.type && (
          <div className="detail-row">
            <span className="label">Тип</span>
            <span className="value">{satellite.type}</span>
          </div>
        )}
      </div>
      {camera && <CameraCoverage settings={camera} onChange={setCamera} footprint={footprint} />}
      <RadioVisibility settings={radio} onChange={setRadio} zone={zone} />
    </div>
  );
}
