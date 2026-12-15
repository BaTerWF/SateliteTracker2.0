"""Database operations for satellites and their orbital elements."""
from sqlalchemy import select
from src.models import Satellite, TLE_Data


class SatelliteRepository:
    def __init__(self, db):
        self.db = db

    def list(self, skip, limit):
        return self.db.query(Satellite).order_by(Satellite.norad_id).offset(skip).limit(limit).all()

    def get(self, norad_id):
        return self.db.query(Satellite).filter(Satellite.norad_id == norad_id).first()

    def latest_tle(self, norad_id):
        return (self.db.query(TLE_Data).filter(TLE_Data.satellite_id == norad_id)
                .order_by(TLE_Data.epoch.desc()).first())

    def history(self, norad_id, limit):
        return (self.db.query(TLE_Data).filter(TLE_Data.satellite_id == norad_id)
                .order_by(TLE_Data.epoch.desc()).limit(limit).all())

    def delete(self, satellite):
        self.db.delete(satellite)
        self.db.commit()

    def latest_elements(self, ids):
        latest = (select(TLE_Data.id).where(TLE_Data.satellite_id == Satellite.norad_id)
                  .order_by(TLE_Data.epoch.desc()).limit(1).correlate(Satellite).scalar_subquery())
        query = (select(Satellite.norad_id, TLE_Data.line1, TLE_Data.line2)
                 .outerjoin(TLE_Data, TLE_Data.id == latest).where(Satellite.norad_id.in_(ids)))
        return {sat: (first, second) for sat, first, second in self.db.execute(query)}
