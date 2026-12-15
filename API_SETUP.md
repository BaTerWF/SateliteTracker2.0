# SatelliteTracker API - Setup Guide

## Overview
SatelliteTracker API is a FastAPI-based RESTful API for tracking satellites, calculating their positions, and managing observer stations.

## Installation

### 1. Install Dependencies
```bash
uv sync
```

### 2. Run Setup Script
This creates database tables and an initial API key:
```bash
uv run python setup_api.py
```

The setup command applies Alembic migrations and prints a new administrator key only
when there is no active administrator. Run it in a trusted terminal. Keep this key
out of Vite and Git. Existing keys migrate to read-only access.

### Docker Compose

Set `POSTGRES_PASSWORD` to a URL-safe value in the environment or a local `.env`
file, then run `docker compose up -d --build`. PostgreSQL stores data in the
`postgres-data` volume. The backend runs schema migrations on startup. For a
new empty database, run `docker compose exec backend python setup_api.py` to
create the first administrator key.

For data from an earlier SQLite deployment, follow the migration instructions
below before creating any keys in PostgreSQL.

### 3. Start the Server
```bash
uvicorn main:app --reload
```

Or simply:
```bash
python main.py
```

The API will be available at: http://localhost:8000

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## Authentication

All endpoints (except root and health check) require an API key via the `X-API-Key` header.

| Role | Permissions |
|---|---|
| viewer | Read satellites, positions, orbits and stations |
| operator | Viewer permissions plus satellite import, TLE updates and station creation |
| admin | Operator permissions plus deletion and API key management |

Create a key with `POST /api/v1/admin/api-keys` using an administrator header and
`{"name":"web","role":"viewer"}`. The default role is viewer. Only use a viewer
key in `frontend/.env` as `VITE_API_KEY` and rebuild the frontend after changes.
Browser users can read this key.

### Example Request
```bash
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/v1/satellites/
```

## Quick Start Guide

### 1. Fetch Satellites from Celestrak
Import satellite groups (stations, starlink, gps, etc.):

```bash
curl -X POST "http://localhost:8000/api/v1/satellites/from-celestrak" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"group": "stations"}'
```

Available groups: `stations`, `starlink`, `gps`, `iridium`, `active`, etc.

### 2. List Satellites
```bash
curl -H "X-API-Key: your-api-key" \
  http://localhost:8000/api/v1/satellites/
```

### 3. Get Satellite Position
```bash
curl -H "X-API-Key: your-api-key" \
  http://localhost:8000/api/v1/satellites/25544/position
```

### 4. Get Orbit Path
```bash
curl -H "X-API-Key: your-api-key" \
  http://localhost:8000/api/v1/satellites/25544/orbit?points_count=100
```

### 5. Create Observer Station
```bash
curl -X POST "http://localhost:8000/api/v1/stations/" \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Station",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "altitude": 10.0
  }'
```

## API Endpoints

### Satellites
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/satellites/from-celestrak` | Fetch satellite group |
| GET | `/api/v1/satellites/` | List all satellites |
| GET | `/api/v1/satellites/{norad_id}` | Get satellite details |
| PUT | `/api/v1/satellites/{norad_id}` | Update TLE from Celestrak |
| POST | `/api/v1/satellites/positions` | Read current positions in one batch (viewer or higher) |
| GET | `/api/v1/satellites/{norad_id}/position` | Get current position |
| GET | `/api/v1/satellites/{norad_id}/orbit` | Get orbit path |
| GET | `/api/v1/satellites/{norad_id}/tle/history` | Get TLE history |
| DELETE | `/api/v1/satellites/{norad_id}` | Delete satellite |

### Batch positions

Send `{"norad_ids":["25544","20580"]}` to `POST /api/v1/satellites/positions`.
Supply 1–1000 string IDs. Repeated IDs are evaluated once, in first occurrence order.
The response contains a shared UTC `timestamp`, a `positions` array with `norad_id`,
`latitude`, `longitude`, `altitude_km` and `speed_kmh`, and an `errors` object keyed
by failed IDs. A valid batch returns HTTP 200 even if an individual ID fails
with `not_found`, `missing_tle` or `calculation_failed`.

### Stations
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/stations/` | Create observer station |
| GET | `/api/v1/stations/` | List stations |
| GET | `/api/v1/stations/{station_id}` | Get station details |
| DELETE | `/api/v1/stations/{station_id}` | Delete station |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/admin/api-keys` | Create new API key |
| GET | `/api/v1/admin/api-keys` | List all API keys |
| DELETE | `/api/v1/admin/api-keys/{key_id}` | Delete API key |

## Background Tasks

Compose runs the scheduler in a dedicated worker. Keep one worker instance.
For a local API-only launch, set `SCHEDULER_ENABLED=true` to run it in the API process.
The daily job at `TLE_UPDATE_TIME=00:00` UTC fetches `TLE_UPDATE_GROUP=active`
once. Only matching satellites already in the database are refreshed. Import
a group first on a new installation. Satellites outside that group need a
separate manual update.

## Database migrations

Back up the database before upgrading. Run `uv run alembic upgrade head`.
If the unique index fails, inspect duplicate satellite and epoch pairs before
retrying. The migration does not discard history.

### CORS Issues
To allow additional origins, edit `src/core/config.py`:

```python
CORS_ORIGINS: List[str] = [
    "http://localhost:3000",
    "http://your-frontend-url.com",
]
```

## Configuration

Environment variables (optional):

```bash
# Create .env file
echo "TLE_UPDATE_TIME=02:00" > .env
echo "DATABASE_URL=postgresql+psycopg://satellite:password@localhost:5432/satellite" >> .env
```

## Development

### Project Structure
```
src/
├── api/              # API routes
│   ├── deps.py       # Dependencies (DB, auth)
│   └── v1/           # API v1 endpoints
│       ├── api.py    # Route aggregation
│       ├── satellites.py
│       ├── stations.py
│       └── admin.py
├── core/             # Core functionality
│   ├── config.py     # Settings
│   └── security.py   # API key auth
├── schemas/          # Pydantic schemas
├── services/         # Business logic
│   ├── celestrak.py  # Celestrak integration
│   ├── calculator.py # Orbit calculations
│   ├── parse_tle.py  # TLE parsing
│   └── scheduler.py  # Background tasks
├── models.py         # SQLAlchemy models
└── database.py       # Database configuration
```

### Testing
```bash
# Start server
uvicorn main:app --reload

# In another terminal, test endpoints
curl http://localhost:8000/health
curl -H "X-API-Key: your-key" http://localhost:8000/api/v1/satellites/
```

## Production Deployment

For production deployment:

1. **Use an ASGI server**:
   ```bash
   uvicorn main:app --workers 1
   ```

2. **Set environment variables**:
   ```bash
   export DATABASE_URL=postgresql+psycopg://satellite:password@localhost:5432/satellite
   export CORS_ORIGINS=["https://your-domain.com"]
   ```

3. **Use a production database** (PostgreSQL recommended)

4. **Set up SSL/TLS** (use reverse proxy like nginx)

5. **Configure proper logging and monitoring**

## License

Your project license here.

## Backend architecture

- `src/api` handles HTTP requests and response validation.
- `src/services` coordinates use cases, including TLE imports and scheduled refreshes.
- `src/domain` contains orbital calculations and TLE parsing.
- `src/repositories` contains database access for satellites, stations, API keys and TLEs.
- `src/infrastructure/celestrak.py` owns HTTP communication with CelesTrak.
- `src/services/scheduler.py` registers the refresh job.

The manual import commits individual records, so an import may be partially saved if a later record fails.

## Scaling configuration

Compose uses PostgreSQL, Redis and one separate worker for scheduled updates.
Keep exactly one worker replica. The API has `SCHEDULER_ENABLED=false` and may
be scaled independently. SQLite remains supported for local development and
migration, and the tests use an in-memory SQLite database.

To copy data from SQLite into PostgreSQL:

1. Stop applications writing to SQLite and make a backup using SQLite's backup
   command. Make sure the source has the current schema.
2. Set `POSTGRES_PASSWORD` to a URL-safe value and start `db`, `redis` and
   `backend`. The backend applies schema migrations to PostgreSQL.
3. The destination satellites, TLE and stations tables must be empty. Existing
   PostgreSQL API keys are preserved. Missing SQLite keys are imported with new
   IDs. Keys already present in PostgreSQL retain their existing permissions.
4. Run `docker compose --profile migration run --build --rm migrate-sqlite`.
   By default the service mounts `./satellites.db` read-only. To choose another
   snapshot, set `SQLITE_SOURCE` to its path before running the command.
5. Verify the printed counts and key access, then start the worker and frontend.
   The SQLite source is not modified and remains your rollback copy.

The copy runs in one transaction. If a target data table is populated, it aborts
without changing the target. For a manually managed PostgreSQL connection,
`python -m scripts.copy_sqlite_to_postgres /path/to/satellites.db --preserve-api-keys`
uses `DATABASE_URL` from the environment. Avoid writing passwords to shell history.

Position calculations use Redis as a shared, short-lived cache in Compose. Keys
include both TLE lines and the five-second UTC interval. Redis runs on the private
Compose network, has a 128 MB eviction limit, and stores entries for 15 seconds.
If Redis is unavailable, the API calculates locally and retries Redis on later
requests. For local API execution, set `REDIS_URL=redis://localhost:6379/0` to
use Redis. If unset, only the bounded per-process cache is used.

`/api/v1/positions/stream` is a WebSocket endpoint. Immediately after connecting,
send a JSON object such as `{"api_key":"YOUR_KEY","norad_ids":["25544"]}`.
Subscriptions accept 1–20000 identifiers. The server sends chunks of up to
1000 positions every five seconds. Each message contains `norad_ids` and a
`final_chunk` flag, in addition to the batch endpoint response fields. The key
is revalidated on each update, and browser origins must match `CORS_ORIGINS`.
Use TLS (`wss://`) outside a trusted local connection. The frontend reconnects
with backoff when the connection is lost. Catalog and orbit requests still use HTTP.
