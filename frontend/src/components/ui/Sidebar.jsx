import { useEffect, useMemo, useRef, useState } from 'react';
import { makeGroups, toggleIds } from '../../utils/layers';
import './Sidebar.css';

function Check({ checked, partial, onChange, label }) {
  const ref = useRef();
  useEffect(() => { if (ref.current) ref.current.indeterminate = partial; }, [partial]);
  return <input ref={ref} type="checkbox" checked={checked} onChange={onChange} aria-label={label} />;
}
export default function Sidebar({ satellites, applied, favorites, setFavorites, settings, setSettings, presets, setPresets, onApply, loading }) {
  const [open, setOpen] = useState(false), [expanded, setExpanded] = useState(new Set()), [draft, setDraft] = useState(new Set(applied));
  const [query, setQuery] = useState(''), [tab, setTab] = useState('all'), [scroll, setScroll] = useState(0), [full, setFull] = useState(false);
  const allowed = tab === 'favorites' ? favorites : tab === 'selected' ? draft : null;
  const groups = useMemo(() => makeGroups(satellites, query, allowed), [satellites, query, allowed]);
  const searching = Boolean(query.trim());
  const rows = useMemo(() => {
    const result = [];
    function walk(nodes, prefix = '', depth = 0) {
      for (const node of nodes.values()) {
        const path = prefix + '/' + node.name;
        const ids = node.satellites.map(s => s.norad_id);
        result.push({ node, path, depth, ids });
        if (!expanded.has(path) && !searching) continue;
        if (node.children.size) walk(node.children, path, depth + 1);
        else node.satellites.forEach(sat => result.push({ sat, depth: depth + 1 }));
      }
    }
    walk(groups);
    return result;
  }, [groups, searching, expanded]);

  function loadPreset(index) {
    if (!index) return;
    const saved = new Set(presets[Number(index)].ids);
    setDraft(new Set(satellites.map(s => s.norad_id).filter(id => saved.has(id))));
  }

  const changeGroup = (ids, checked) => {
    if (checked && ids.length >= 500 && !window.confirm(`Выбрать ${ids.length} спутников? Это может снизить производительность.`)) return;
    setDraft(old => toggleIds(old, ids, checked));
  };
  const show = () => { setDraft(new Set(applied)); setScroll(0); setOpen(true); };
  const start = Math.max(0, Math.min(Math.floor(scroll / 40) - 5, rows.length - 35)), end = Math.min(rows.length, start + 35);
  return <>
    <button disabled={loading} className="layers-trigger" onClick={show}>🛰 {applied.size ? `Спутники · ${applied.size}` : 'Выбрать спутники'}</button>
    {open && <section className={`layers-panel ${full ? 'full' : ''}`} aria-label="Спутники">
      <header><h2>Спутники</h2><div><button className="expand-panel" onClick={() => setFull(!full)} aria-label="Изменить размер панели">↕</button><button onClick={() => setOpen(false)} aria-label="Закрыть">✕</button></div></header>
      <input className="layers-search" placeholder="Поиск по названию или NORAD ID" value={query} onChange={e => { setQuery(e.target.value); setScroll(0); }} />
      <div className="tabs">{[['all','Все'],['favorites','Избранные'],['selected',`Выбранные ${draft.size}`]].map(([id,label]) => <button key={id} className={tab === id ? 'active' : ''} onClick={() => {setTab(id); setScroll(0);}}>{label}</button>)}</div>
      <div className="layers-options"><label><input type="checkbox" checked={settings.markers} onChange={e => setSettings({ ...settings, markers: e.target.checked })} /> Маркеры</label>
        <select aria-label="Сохранённые наборы" value="" onChange={e => loadPreset(e.target.value)}><option value="">Сохранённые наборы</option>{presets.map((p,i) => <option value={i} key={i}>{p.name}</option>)}</select>
        <button onClick={() => { const name = window.prompt('Название набора'); if (name?.trim()) setPresets([...presets.filter(p => p.name !== name.trim()), { name: name.trim(), ids: [...draft] }]); }}>Сохранить набор</button>
        {presets.length > 0 && <button onClick={() => { const name = window.prompt('Название набора для удаления'); if (name) setPresets(presets.filter(p => p.name !== name)); }}>Удалить набор</button>}
      </div>
      {(query || tab !== 'all') && <div className="hint">Выбор группы относится только к объектам текущего списка.</div>}
      <div key={tab + query} className="layers-list" onScroll={e => setScroll(e.currentTarget.scrollTop)}>
        {!rows.length && <p className="hint">{loading ? 'Загрузка каталога…' : 'Спутники не найдены'}</p>}
        <div style={{ height: rows.length * 40, position: 'relative' }}>
          {rows.slice(start, end).map(({ node, path, depth, ids, sat }, i) => {
            const style = { top: (start + i) * 40, paddingLeft: (node ? 8 : 30) + depth * 18 };
            if (node) {
              const count = ids.filter(id => draft.has(id)).length;
              const shown = searching || expanded.has(path);
              return (
                <div className="layer-row" key={path} style={style}>
                  <button className="disclosure" disabled={searching} aria-expanded={shown}
                    aria-label={`${shown ? 'Свернуть' : 'Раскрыть'} ${node.name}`}
                    onClick={() => setExpanded(toggleIds(expanded, [path], !shown))}>
                    {shown ? '▾' : '▸'}
                  </button>
                  <Check checked={count === ids.length} partial={count > 0 && count < ids.length}
                    label={`Выбрать ${node.name}`} onChange={e => changeGroup(ids, e.target.checked)} />
                  <button className="row-name" disabled={searching} title={node.name}
                    onClick={() => setExpanded(toggleIds(expanded, [path], !shown))}>{node.name}</button>
                  <small>{count}/{ids.length}</small>
                </div>
              );
            }

            const id = sat.norad_id;
            const favorite = favorites.has(id);
            return (
              <div className="layer-row" key={id} style={style}>
                <label className="sat-choice">
                  <Check checked={draft.has(id)} label={`Выбрать ${sat.name}`}
                    onChange={e => setDraft(toggleIds(draft, [id], e.target.checked))} />
                  <span className="row-name" title={sat.name}>{sat.name} <small>{id}</small></span>
                </label>
                <button aria-label={`${favorite ? 'Убрать из избранного' : 'В избранное'} ${sat.name}`}
                  onClick={() => setFavorites(toggleIds(favorites, [id], !favorite))}>
                  {favorite ? '★' : '☆'}
                </button>
              </div>
            );
          })}
        </div>
      </div>
      <footer><span>Выбрано: {draft.size}</span><div><button onClick={() => setDraft(new Set())}>Сбросить</button><button className="apply" onClick={() => {onApply(draft); setOpen(false);}}>{draft.size ? `Показать ${draft.size}` : 'Скрыть все'}</button></div></footer>
    </section>}
  </>;
}
