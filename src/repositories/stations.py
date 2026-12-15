from src.models import ObserverStation


class StationRepository:
    def __init__(self, db):
        self.db = db

    def get(self, station_id):
        return self.db.query(ObserverStation).filter_by(id=station_id).first()

    def by_name(self, name):
        return self.db.query(ObserverStation).filter_by(name=name).first()

    def list(self, skip, limit):
        return self.db.query(ObserverStation).offset(skip).limit(limit).all()

    def create(self, data):
        station = ObserverStation(**data)
        self.db.add(station)
        self.db.commit()
        self.db.refresh(station)
        return station

    def delete(self, station):
        self.db.delete(station)
        self.db.commit()
