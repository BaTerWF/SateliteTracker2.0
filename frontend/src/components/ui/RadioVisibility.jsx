export default function RadioVisibility({ settings, onChange, zone }) {
  const update = patch => onChange({ ...settings, ...patch });
  const observer = zone?.observer;
  return (
    <section className="radio-panel">
      <label className="radio-toggle">
        <input type="checkbox" checked={settings.enabled}
          onChange={event => update({ enabled: event.target.checked })} />
        Радиовидимость
      </label>
      {settings.enabled && (zone ? <>
        <label>Минимальный угол места <b>{settings.minimum}°</b>
          <input type="range" min="0" max="89" value={settings.minimum}
            onChange={event => update({ minimum: Number(event.target.value) })} />
        </label>
        <div className="detail-row">Радиус зоны <b>{Math.round(zone.radiusKm)} км</b></div>
        <strong>Наземная точка</strong>
        <div className="radio-coordinates">
          <label>Широта, °
            <input inputMode="decimal" placeholder="−90 … 90" value={settings.latitude}
              onChange={event => update({ latitude: event.target.value })} />
          </label>
          <label>Долгота, °
            <input inputMode="decimal" placeholder="−180 … 180" value={settings.longitude}
              onChange={event => update({ longitude: event.target.value })} />
          </label>
        </div>
        {observer ? <>
          <strong role="status" style={{ color: observer.visible ? '#62ff96' : '#ffc164' }}>
            {observer.visible ? 'В зоне радиовидимости' : 'Вне зоны радиовидимости'}
          </strong>
          <div className="detail-row">Угол места <b>{observer.elevation.toFixed(1)}°</b></div>
          <div className="detail-row">Дальность <b>{Math.round(observer.rangeKm)} км</b></div>
        </> : <small>Введите широту от −90 до 90° и долготу от −180 до 180° для проверки точки.</small>}
        <small>Прямая видимость на уровне моря без учёта рельефа и рефракции. Приём сигнала не гарантирован.</small>
      </> : <small>Нет данных для расчёта зоны.</small>)}
    </section>
  );
}
