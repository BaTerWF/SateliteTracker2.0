from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.api.deps import get_db, get_current_api_key, require_operator, require_admin
from src.schemas.satellite import SatelliteResponse, SatelliteDetail, SatelliteFromCelestrak
from src.schemas.tle import PositionsQuery, PositionsResponse, TLEResponse, SatellitePosition, OrbitPath
from src.services.celestrak import CelestrakService
from src.services.satellites import SatelliteService, SatelliteNotFound, SatelliteCalculationError
from src.services.tracking import get_positions

router = APIRouter()


def satellite_service(db: Session = Depends(get_db)) -> SatelliteService:
    return SatelliteService(db)


def invoke(operation, *args):
    try:
        return operation(*args)
    except SatelliteNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except SatelliteCalculationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post('/from-celestrak', response_model=dict)
async def fetch_satellites_from_celestrak(group_data: SatelliteFromCelestrak, db: Session = Depends(get_db), api_key: str = Depends(require_operator)):
    async with CelestrakService() as service:
        return await service.fetch_and_import_group(group_data.group, db)


@router.get('/', response_model=List[SatelliteResponse])
def list_satellites(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=1000), service: SatelliteService = Depends(satellite_service), api_key: str = Depends(get_current_api_key)):
    return service.list(skip, limit)


@router.post('/positions', response_model=PositionsResponse)
def get_satellite_positions(query: PositionsQuery, db: Session = Depends(get_db), api_key: str = Depends(get_current_api_key)):
    return get_positions(db, query.norad_ids)


@router.get('/{norad_id}', response_model=SatelliteDetail)
def get_satellite(norad_id: str, service: SatelliteService = Depends(satellite_service), api_key: str = Depends(get_current_api_key)):
    return invoke(service.detail, norad_id)


@router.put('/{norad_id}', response_model=dict)
async def update_satellite_tle(norad_id: str, db: Session = Depends(get_db), service: SatelliteService = Depends(satellite_service), api_key: str = Depends(require_operator)):
    invoke(service.get, norad_id)
    async with CelestrakService() as celestrak:
        result = await celestrak.update_satellite(norad_id, db)
    if not result:
        raise HTTPException(status_code=404, detail=f'Satellite {norad_id} not found on Celestrak')
    return result


@router.get('/{norad_id}/position', response_model=SatellitePosition)
def get_satellite_position(norad_id: str, timestamp: Optional[datetime] = Query(None, description='Calculation time (UTC). Defaults to now.'), service: SatelliteService = Depends(satellite_service), api_key: str = Depends(get_current_api_key)):
    return invoke(service.position, norad_id, timestamp)


@router.get('/{norad_id}/orbit', response_model=OrbitPath)
def get_satellite_orbit(norad_id: str, points_count: int = Query(100, ge=10, le=1000, description='Number of points in orbit path'), timestamp: Optional[datetime] = Query(None, description='Start time for orbit calculation. Defaults to now.'), service: SatelliteService = Depends(satellite_service), api_key: str = Depends(get_current_api_key)):
    return invoke(service.orbit, norad_id, timestamp, points_count)


@router.get('/{norad_id}/tle/history', response_model=List[TLEResponse])
def get_tle_history(norad_id: str, limit: int = Query(100, ge=1, le=1000), service: SatelliteService = Depends(satellite_service), api_key: str = Depends(get_current_api_key)):
    return invoke(service.history, norad_id, limit)


@router.delete('/{norad_id}', response_model=dict)
def delete_satellite(norad_id: str, service: SatelliteService = Depends(satellite_service), api_key: str = Depends(require_admin)):
    return invoke(service.delete, norad_id)
