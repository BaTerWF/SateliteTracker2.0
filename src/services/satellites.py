"""Satellite catalog and orbit use cases."""
from datetime import datetime

from src.domain.orbit import generate_orbit_path, get_satellite_data
from src.repositories.satellites import SatelliteRepository
from src.schemas.satellite import SatelliteDetail
from src.schemas.tle import OrbitPath, OrbitPathPoint, SatellitePosition, TLEResponse


class SatelliteNotFound(Exception):
    pass


class SatelliteCalculationError(Exception):
    pass


class SatelliteService:
    def __init__(self, db):
        self.repository = SatelliteRepository(db)

    def list(self, skip, limit):
        return self.repository.list(skip, limit)

    def get(self, norad_id):
        satellite = self.repository.get(norad_id)
        if satellite is None:
            raise SatelliteNotFound(f"Satellite with NORAD ID {norad_id} not found")
        return satellite

    def latest_tle(self, norad_id):
        self.get(norad_id)
        tle = self.repository.latest_tle(norad_id)
        if tle is None:
            raise SatelliteNotFound(f"No TLE data found for satellite {norad_id}")
        return tle

    def detail(self, norad_id):
        result = SatelliteDetail.model_validate(self.get(norad_id))
        tle = self.repository.latest_tle(norad_id)
        if tle:
            result.latest_tle = TLEResponse.model_validate(tle)
        return result

    def position(self, norad_id, timestamp):
        tle = self.latest_tle(norad_id)
        try:
            return SatellitePosition(**get_satellite_data(tle.line1, tle.line2, timestamp or datetime.utcnow()))
        except ValueError as exc:
            raise SatelliteCalculationError(f"Error calculating position: {exc}") from exc

    def orbit(self, norad_id, timestamp, points_count):
        tle = self.latest_tle(norad_id)
        try:
            points = generate_orbit_path(tle.line1, tle.line2, timestamp or datetime.utcnow(), points_count=points_count)
            return OrbitPath(satellite_id=norad_id, points=[OrbitPathPoint(**p) for p in points], generated_at=datetime.utcnow())
        except ValueError as exc:
            raise SatelliteCalculationError(f"Error generating orbit path: {exc}") from exc

    def history(self, norad_id, limit):
        self.get(norad_id)
        return self.repository.history(norad_id, limit)

    def delete(self, norad_id):
        satellite = self.get(norad_id)
        name = satellite.name
        self.repository.delete(satellite)
        return {"status": "deleted", "norad_id": norad_id, "name": name}
