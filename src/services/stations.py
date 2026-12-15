from src.repositories.stations import StationRepository


class StationNotFound(Exception):
    pass


class StationConflict(Exception):
    pass


class StationService:
    def __init__(self, db):
        self.repository = StationRepository(db)

    def get(self, station_id):
        station = self.repository.get(station_id)
        if station is None:
            raise StationNotFound(f'Observer station with ID {station_id} not found')
        return station

    def list(self, skip, limit):
        return self.repository.list(skip, limit)

    def create(self, station):
        if self.repository.by_name(station.name):
            raise StationConflict(f"Station with name '{station.name}' already exists")
        return self.repository.create(station.model_dump())

    def delete(self, station_id):
        station = self.get(station_id)
        name = station.name
        self.repository.delete(station)
        return {'status': 'deleted', 'station_id': station_id, 'name': name}
