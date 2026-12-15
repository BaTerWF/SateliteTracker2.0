# Graph Report - SateliteTracker2.0  (2026-12-15)

## Corpus Check
- Corpus is ~8,737 words - fits in a single context window. You may not need a graph.

## Summary
- 363 nodes · 665 edges · 17 communities (11 shown, 6 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 36 edges (avg confidence: 0.92)
- Token cost: external API 0; host-agent semantic extraction tokens were not measured.

## Community Hubs (Navigation)
- API и зависимости
- Спутники и маршруты
- Модели и Celestrak
- React и 3D-сцена
- Docker Compose
- API-ключи и настройка
- Зависимости frontend
- Запуск FastAPI
- Миграции базы данных
- Документация API
- Расчёт орбит
- Планировщик TLE
- Метаданные проекта
- Документация проекта

## God Nodes (most connected - your core abstractions)
1. `CelestrakService` - 19 edges
2. `Satellite` - 15 edges
3. `APIKey` - 12 edges
4. `TLEScheduler` - 12 edges
5. `react` - 11 edges
6. `get_satellite_orbit()` - 10 edges
7. `TLE_Data` - 10 edges
8. `get_satellite_position()` - 9 edges
9. `get_satellite_data()` - 9 edges
10. `backend` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Frontend REST API integration` --semantically_similar_to--> `SatelliteTracker API setup`  [INFERRED] [semantically similar]
  frontend/README.md → API_SETUP.md
- `create_initial_api_key()` --calls--> `APIKey`  [EXTRACTED]
  setup_api.py → src/models.py
- `Earth textures` --conceptually_related_to--> `Earth day color map`  [INFERRED]
  frontend/README.md → frontend/public/textures/8k_earth_daymap.jpg
- `Earth textures` --conceptually_related_to--> `Earth surface normal map`  [INFERRED]
  frontend/README.md → frontend/public/textures/8k_earth_normal_map.jpeg
- `Earth textures` --conceptually_related_to--> `Earth land and ocean specular map`  [INFERRED]
  frontend/README.md → frontend/public/textures/8k_earth_specular_map.jpeg

## Import Cycles
- None detected.

## Communities (17 total, 6 thin omitted)

### Community 0 - "API и зависимости"
Cohesion: 0.06
Nodes (14): get_current_api_key(), get_db(), create_station(), delete_station(), get_station(), list_stations(), Settings, Config (+6 more)

### Community 1 - "Спутники и маршруты"
Cohesion: 0.09
Nodes (18): delete_satellite(), fetch_satellites_from_celestrak(), get_satellite(), get_satellite_orbit(), get_satellite_position(), get_tle_history(), list_satellites(), SatelliteBase (+10 more)

### Community 2 - "Модели и Celestrak"
Cohesion: 0.08
Nodes (13): update_satellite_tle(), Base, APIKey, ObserverStation, Satellite, TLE_Data, CelestrakService, fetch_and_import_group() (+5 more)

### Community 3 - "React и 3D-сцена"
Cohesion: 0.11
Nodes (22): dependencies, react@^18.3.1, react-dom@^18.3.1, @react-three/drei@^9.122.0, @react-three/fiber@^8.18.0, three@^0.164.1, App(), Earth() (+14 more)

### Community 4 - "Docker Compose"
Cohesion: 0.07
Nodes (28): build, condition, container_name, environment, healthcheck, ports, restart, volumes (+20 more)

### Community 5 - "API-ключи и настройка"
Cohesion: 0.11
Nodes (11): create_initial_api_key(), main(), setup_database(), create_api_key(), delete_api_key(), generate_api_key(), list_api_keys(), APIKeyBase (+3 more)

### Community 6 - "Зависимости frontend"
Cohesion: 0.09
Nodes (22): axios@^1.18.0, devDependencies, @types/react@^18.3.3, @types/react-dom@^18.3.0, vite@^5.2.11, @vitejs/plugin-react@^4.3.1, name, private (+14 more)

### Community 7 - "Запуск FastAPI"
Cohesion: 0.10
Nodes (6): health_check(), lifespan(), root(), sqlalchemy_exception_handler(), validation_exception_handler(), value_error_handler()

### Community 8 - "Миграции базы данных"
Cohesion: 0.16
Nodes (4): run_migrations_offline(), run_migrations_online(), upgrade(), upgrade()

### Community 9 - "Документация API"
Cohesion: 0.12
Nodes (16): API key administration, SatelliteTracker API setup, API key authentication, Celestrak satellite import, Production deployment, Satellite endpoints, Scheduled TLE updates, Observer station endpoints (+8 more)

### Community 10 - "Расчёт орбит"
Cohesion: 0.24
Nodes (5): calculate_speed_kmh(), ecef_to_geodetic(), generate_orbit_path(), get_satellite_data(), teme_to_ecef()

## Knowledge Gaps
- **14 isolated node(s):** `satelitetracker2-0`, `API key authentication`, `Celestrak satellite import`, `Satellite endpoints`, `Observer station endpoints` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 162 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CelestrakService` connect `Модели и Celestrak` to `API и зависимости`, `Спутники и маршруты`, `Планировщик TLE`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Satellite` (e.g. with `delete_satellite()` and `get_satellite()`) actually correct?**
  _`Satellite` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `satelitetracker2-0`, `API key authentication`, `Celestrak satellite import` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `API и зависимости` be split into smaller, more focused modules?**
  _Cohesion score 0.058001397624039136 - nodes in this community are weakly interconnected._
- **Why does `TLEScheduler` connect `Планировщик TLE` to `API и зависимости`, `Модели и Celestrak`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `APIKey` (e.g. with `delete_api_key()` and `list_api_keys()`) actually correct?**
  _`APIKey` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `Спутники и маршруты` be split into smaller, more focused modules?**
  _Cohesion score 0.08599290780141844 - nodes in this community are weakly interconnected._
## Ограничения проверки графа

Диагностика исходных связей обнаружила 87 ссылок на отсутствующие узлы, 4 петли и 26 пар узлов с несколькими связями, которые могут объединяться в неориентированном графе. Некоторые узлы созданы автоматически при сборке, поэтому полноту и типы связей следует проверять по исходному коду.
