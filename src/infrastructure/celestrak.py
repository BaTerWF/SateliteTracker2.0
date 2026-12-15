"""HTTP access to CelesTrak, without database or scheduling dependencies."""
import httpx
from src.core.config import settings


class CelestrakClient:
    def __init__(self, client: httpx.AsyncClient | None = None):
        self._client = client
        self._owns_client = client is None

    async def __aenter__(self):
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._owns_client and self._client is not None:
            await self._client.aclose()
            self._client = None

    async def fetch_tle_group(self, group: str) -> list[str]:
        response = await self._client.get(settings.CELESTRAK_GROUP_URL.format(group=group))
        response.raise_for_status()
        return response.text.strip().splitlines()

    async def fetch_satellite_tle(self, norad_id: str) -> list[str] | None:
        response = await self._client.get(settings.CELESTRAK_SATELLITE_URL.format(norad_id=norad_id))
        if response.status_code == 404:
            return None
        response.raise_for_status()
        lines = response.text.strip().splitlines()
        return lines if len(lines) >= 3 else None
