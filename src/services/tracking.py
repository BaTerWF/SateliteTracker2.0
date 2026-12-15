from datetime import UTC, datetime
from functools import lru_cache

from sqlalchemy.orm import Session

from src.repositories.satellites import SatelliteRepository
from src.schemas.tle import PositionItem, PositionsResponse
from src.domain.orbit import get_satellite_data
from src.infrastructure.position_cache import cache_key, get_many, set_many


@lru_cache(maxsize=50000)
def cached_position(line1, line2, timestamp):
    return get_satellite_data(line1, line2, timestamp)


def get_positions(db: Session, norad_ids: list[str]) -> PositionsResponse:
    ids = list(dict.fromkeys(norad_ids))
    elements = SatelliteRepository(db).latest_elements(ids)
    timestamp = datetime.now(UTC).replace(microsecond=0)
    timestamp = timestamp.replace(second=(timestamp.second // 5) * 5)
    positions = []
    errors = {}
    keys = {sat: cache_key(first, second, timestamp)
            for sat, (first, second) in elements.items() if first and second}
    cached = get_many(list(keys.values()))
    pending = {}
    for sat in ids:
        if sat not in elements:
            errors[sat] = "not_found"
            continue
        first, second = elements[sat]
        if first is None or second is None:
            errors[sat] = "missing_tle"
            continue
        try:
            key = keys[sat]
            data = cached.get(key)
            if data is None:
                data = cached_position(first, second, timestamp)
                pending[key] = {k: v for k, v in data.items() if k != 'time'}
            positions.append(PositionItem(norad_id=sat, **data))
        except (ValueError, ArithmeticError):
            errors[sat] = "calculation_failed"
    set_many(pending)
    return PositionsResponse(timestamp=timestamp, positions=positions, errors=errors)
