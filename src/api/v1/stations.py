from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from src.api.deps import get_db, get_current_api_key, require_operator, require_admin
from src.schemas.station import StationCreate, StationResponse
from src.services.stations import StationService, StationNotFound, StationConflict

router = APIRouter()


def station_service(db: Session = Depends(get_db)) -> StationService:
    return StationService(db)


def invoke(operation, *args):
    try:
        return operation(*args)
    except StationNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except StationConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post('/', response_model=StationResponse)
def create_station(station: StationCreate, service: StationService = Depends(station_service), api_key: str = Depends(require_operator)):
    return invoke(service.create, station)


@router.get('/', response_model=List[StationResponse])
def list_stations(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000), service: StationService = Depends(station_service), api_key: str = Depends(get_current_api_key)):
    return service.list(skip, limit)


@router.get('/{station_id}', response_model=StationResponse)
def get_station(station_id: int, service: StationService = Depends(station_service), api_key: str = Depends(get_current_api_key)):
    return invoke(service.get, station_id)


@router.delete('/{station_id}', response_model=dict)
def delete_station(station_id: int, service: StationService = Depends(station_service), api_key: str = Depends(require_admin)):
    return invoke(service.delete, station_id)
