from pydantic import BaseModel, ConfigDict, Field, FiniteFloat
from datetime import datetime
from typing import Annotated, List, Literal, Optional


class TLEResponse(BaseModel):
    """Schema for TLE data response."""
    id: int
    satellite_id: str
    epoch: datetime
    bstar: float
    inclination: float
    raan: float
    eccentricity: float
    arg_perigee: float
    mean_anomaly: float
    mean_motion: float
    rev_num_at_epoch: int
    line1: str
    line2: str

    model_config = ConfigDict(from_attributes=True)


class SatellitePosition(BaseModel):
    """Schema for satellite position data."""
    time: datetime
    latitude: float
    longitude: float
    altitude_km: float
    speed_kmh: float
    ecef: dict


class PositionsQuery(BaseModel):
    norad_ids: list[Annotated[str, Field(min_length=1, max_length=5, pattern=r"^[a-zA-Z0-9]+$")]] = Field(
        min_length=1, max_length=1000
    )


class PositionItem(BaseModel):
    norad_id: str
    latitude: FiniteFloat
    longitude: FiniteFloat
    altitude_km: FiniteFloat
    speed_kmh: FiniteFloat


class PositionsResponse(BaseModel):
    timestamp: datetime
    positions: list[PositionItem]
    errors: dict[str, Literal["not_found", "missing_tle", "calculation_failed"]]


class OrbitPathPoint(BaseModel):
    """Schema for a single point in orbit path."""
    time: str
    lat: float
    lon: float
    alt: float


class OrbitPath(BaseModel):
    """Schema for orbit path response."""
    satellite_id: str
    points: List[OrbitPathPoint]
    generated_at: datetime


class PositionQuery(BaseModel):
    """Schema for position query parameters."""
    timestamp: Optional[datetime] = None


class OrbitQuery(BaseModel):
    """Schema for orbit path query parameters."""
    points_count: int = 100
    timestamp: Optional[datetime] = None
