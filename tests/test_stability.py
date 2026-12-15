import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from src.database import Base, get_db
from src.models import APIKey, Satellite, TLE_Data
from src.services.scheduler import scheduler
from src.services.tle_refresh import refresh_tracked


class StabilityTests(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://", poolclass=StaticPool,
                               connect_args={"check_same_thread": False})
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.sessions = sessionmaker(engine)
        with self.sessions.begin() as db:
            for role in ("viewer", "operator", "admin"):
                db.add(APIKey(key=role, name=role, role=role))
            db.add(APIKey(key="disabled", name="disabled", role="admin", is_active=False))

    def test_permissions_and_schedule(self):
        def database():
            with self.sessions() as db:
                yield db

        app.dependency_overrides[get_db] = database
        self.addCleanup(app.dependency_overrides.pop, get_db)
        with patch("src.core.security.SessionLocal", self.sessions), \
                patch("src.core.config.settings.SCHEDULER_ENABLED", True), \
                TestClient(app) as client:
            scheduler.start()
            jobs = scheduler.scheduler.get_jobs()
            self.assertEqual(len(jobs), 1)
            self.assertEqual(str(jobs[0].trigger.timezone), "UTC")
            keys = "/api/v1/admin/api-keys"
            sats = "/api/v1/satellites/"
            for role, read, write, delete, manage in [
                ("disabled", 401, 401, 401, 401),
                ("viewer", 200, 403, 403, 403),
                ("operator", 200, 404, 403, 403),
                ("admin", 200, 404, 404, 200),
            ]:
                client.headers["X-API-Key"] = role
                self.assertEqual(client.get(sats).status_code, read)
                self.assertEqual(client.put(sats + "999").status_code, write)
                self.assertEqual(client.delete(sats + "999").status_code, delete)
                self.assertEqual(client.get(keys).status_code, manage)
            response = client.post(keys, json={"name": "new"})
            self.assertEqual(response.json()["role"], "viewer")
            self.assertNotIn(response.json()["key"], client.get(keys).text)

    def test_station_lifecycle(self):
        def database():
            with self.sessions() as db:
                yield db

        app.dependency_overrides[get_db] = database
        self.addCleanup(app.dependency_overrides.pop, get_db)
        with patch("src.core.security.SessionLocal", self.sessions), TestClient(app) as client:
            client.headers["X-API-Key"] = "admin"
            payload = {"name": "Test station", "latitude": 10, "longitude": 20, "altitude": 0}
            created = client.post("/api/v1/stations/", json=payload)
            self.assertEqual(created.status_code, 200)
            station_id = created.json()["id"]
            self.assertEqual(client.post("/api/v1/stations/", json=payload).status_code, 409)
            self.assertEqual(client.get(f"/api/v1/stations/{station_id}").json()["name"], "Test station")
            self.assertEqual(client.delete(f"/api/v1/stations/{station_id}").status_code, 200)
            self.assertEqual(client.get(f"/api/v1/stations/{station_id}").status_code, 404)

    def test_batch_positions(self):
        def database():
            with self.sessions() as db:
                yield db

        app.dependency_overrides[get_db] = database
        self.addCleanup(app.dependency_overrides.pop, get_db)
        with self.sessions.begin() as db:
            db.add_all([Satellite(norad_id=s, name=s) for s in ("25544", "12345", "999")])
        lines = [
            "1 25544U 98067A   24001.50000000  .00010000  00000-0  18000-3 0  9990",
            "2 25544  51.6400 120.0000 0005000  12.0000  34.0000 15.50000000123456",
        ]
        with patch("src.services.tle_refresh.SessionLocal", self.sessions):
            refresh_tracked(lines + [line.replace("25544", "12345") for line in lines])
        with patch("src.core.security.SessionLocal", self.sessions), TestClient(app) as client:
            url = "/api/v1/satellites/positions"
            body = {"norad_ids": ["25544", "12345", "999", "888", "25544"]}
            self.assertEqual(client.post(url, json=body).status_code, 401)
            client.headers["X-API-Key"] = "viewer"
            for ids in ([], ["1"] * 1001, [""]):
                self.assertEqual(client.post(url, json={"norad_ids": ids}).status_code, 422)
            from src.services.tracking import cached_position
            cached_position.cache_clear()
            with patch("src.services.tracking.get_satellite_data", side_effect=[
                dict(latitude=1, longitude=2, altitude_km=400, speed_kmh=27000),
                ValueError("invalid elements"),
            ]) as calculate:
                response = client.post(url, json=body)
                self.assertEqual(response.status_code, 200)
                data = response.json()
                self.assertEqual([p["norad_id"] for p in data["positions"]], ["25544"])
                self.assertEqual(data["errors"], {
                    "12345": "calculation_failed", "999": "missing_tle", "888": "not_found",
                })
                self.assertEqual(calculate.call_count, 2)
                self.assertEqual(calculate.call_args_list[0].args[2], calculate.call_args_list[1].args[2])

    def test_refresh_only_tracked_once(self):
        lines = [
            "1 25544U 98067A   24001.50000000  .00010000  00000-0  18000-3 0  9990",
            "2 25544  51.6400 120.0000 0005000  12.0000  34.0000 15.50000000123456",
        ]
        lines += [line.replace("25544", "12345") for line in lines]
        with self.sessions.begin() as db:
            db.add(Satellite(norad_id="25544", name="ISS"))
        with patch("src.services.tle_refresh.SessionLocal", self.sessions):
            refresh_tracked(lines)
            refresh_tracked(lines)
        with self.sessions() as db:
            self.assertEqual(list(db.scalars(select(TLE_Data.satellite_id))), ["25544"])
            self.assertEqual(list(db.scalars(select(Satellite.norad_id))), ["25544"])
