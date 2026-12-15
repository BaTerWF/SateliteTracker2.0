from src.models import APIKey


class APIKeyRepository:
    def __init__(self, db):
        self.db = db

    def by_name(self, name):
        return self.db.query(APIKey).filter_by(name=name).first()

    def get(self, key_id):
        return self.db.query(APIKey).filter_by(id=key_id).first()

    def list(self):
        return self.db.query(APIKey).all()

    def create(self, **fields):
        key = APIKey(**fields)
        self.db.add(key)
        self.db.commit()
        self.db.refresh(key)
        return key

    def delete(self, key):
        self.db.delete(key)
        self.db.commit()
