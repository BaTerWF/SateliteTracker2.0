import secrets
from datetime import datetime
from src.repositories.api_keys import APIKeyRepository
from src.schemas.api_key import APIKeyResponse, APIKeyCreateResponse


class KeyNotFound(Exception):
    pass


class KeyConflict(Exception):
    pass


class APIKeyService:
    def __init__(self, db):
        self.repository = APIKeyRepository(db)

    def create(self, data):
        if self.repository.by_name(data.name):
            raise KeyConflict(f"API key with name '{data.name}' already exists")
        key = self.repository.create(key=f'stk_{secrets.token_urlsafe(32)}', name=data.name,
                                     role=data.role, is_active=True, created_at=datetime.utcnow())
        return APIKeyCreateResponse.model_validate(key, from_attributes=True)

    def list(self):
        return [APIKeyResponse(id=k.id, key='****' + k.key[-4:] if len(k.key) > 4 else '****',
                               name=k.name, role=k.role, is_active=k.is_active, created_at=k.created_at)
                for k in self.repository.list()]

    def delete(self, key_id, current_key):
        key = self.repository.get(key_id)
        if key is None:
            raise KeyNotFound(f'API key with ID {key_id} not found')
        if key.key == current_key:
            raise KeyConflict('Cannot delete your own key')
        name = key.name
        self.repository.delete(key)
        return {'status': 'deleted', 'key_id': key_id, 'name': name}
