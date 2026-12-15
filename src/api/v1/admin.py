from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.api.deps import get_db, require_admin
from src.schemas.api_key import APIKeyCreate, APIKeyResponse, APIKeyCreateResponse
from src.services.api_keys import APIKeyService, KeyConflict, KeyNotFound

router = APIRouter()


def key_service(db: Session = Depends(get_db)) -> APIKeyService:
    return APIKeyService(db)


def invoke(operation, *args):
    try:
        return operation(*args)
    except KeyNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except KeyConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post('/api-keys', response_model=APIKeyCreateResponse)
def create_api_key(key_data: APIKeyCreate, service: APIKeyService = Depends(key_service), api_key: str = Depends(require_admin)):
    return invoke(service.create, key_data)


@router.get('/api-keys', response_model=List[APIKeyResponse])
def list_api_keys(service: APIKeyService = Depends(key_service), api_key: str = Depends(require_admin)):
    return service.list()


@router.delete('/api-keys/{key_id}', response_model=dict)
def delete_api_key(key_id: int, service: APIKeyService = Depends(key_service), api_key: str = Depends(require_admin)):
    return invoke(service.delete, key_id, api_key)
