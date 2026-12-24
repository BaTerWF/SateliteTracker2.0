export default function CameraCoverage({ settings, onChange, footprint }) {
  return (
    <section className="radio-panel camera-panel">
      <label className="radio-toggle">
        <input type="checkbox" checked={settings.enabled}
          onChange={event => onChange({ ...settings, enabled: event.target.checked })} />
        Зона съёмки камеры
      </label>
      {settings.enabled && <>
        <label>Полный угол обзора <b>{settings.fieldOfView}°</b>
          <input type="range" min="0.1" max="180" step="0.1" value={settings.fieldOfView}
            onChange={event => onChange({ ...settings, fieldOfView: Number(event.target.value) })} />
        </label>
        {footprint ? <>
          <div className="detail-row">Радиус на Земле <b>{footprint.radiusKm.toFixed(1)} км</b></div>
          <div className="detail-row">Диаметр зоны <b>{(2 * footprint.radiusKm).toFixed(1)} км</b></div>
          {footprint.horizonLimited && <small>Зона ограничена горизонтом.</small>}
        </> : <small>Нет данных для расчёта зоны.</small>}
        <small>Оценка для кругового поля зрения при съёмке вертикально вниз. Угол задан вручную. В каталоге нет параметров камеры.</small>
      </>}
    </section>
  );
}
