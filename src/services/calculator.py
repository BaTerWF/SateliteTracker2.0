"""Compatibility imports for the orbital calculation module."""
from src.domain.orbit import (  # noqa: F401
    WGS84_A, WGS84_B, WGS84_E2, WGS84_F,
    calculate_speed_kmh, ecef_to_geodetic, generate_orbit_path,
    get_satellite_data, teme_to_ecef,
)
