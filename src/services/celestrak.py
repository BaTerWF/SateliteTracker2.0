"""Import use cases orchestrating a CelesTrak client and TLE storage."""
import logging
from typing import Optional

from sqlalchemy.orm import Session

from src.domain.tle import parse_tle_to_dict
from src.infrastructure.celestrak import CelestrakClient
from src.repositories.tle import save_tle_to_db

logger = logging.getLogger(__name__)


class CelestrakService:
    def __init__(self, client=None):
        self.client = client or CelestrakClient()

    async def __aenter__(self):
        await self.client.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.__aexit__(exc_type, exc_val, exc_tb)

    async def fetch_tle_group(self, group: str) -> list[str]:
        return await self.client.fetch_tle_group(group)

    async def fetch_satellite_tle(self, norad_id: str) -> Optional[list[str]]:
        return await self.client.fetch_satellite_tle(norad_id)

    async def import_to_database(self, tle_lines: list[str], db: Session, group_name: Optional[str] = None) -> int:
        count = 0
        i = 0
        while i + 2 < len(tle_lines):
            name, line1, line2 = (line.strip() for line in tle_lines[i:i + 3])
            if not line1.startswith('1 ') or not line2.startswith('2 '):
                i += 1
                continue
            try:
                if line1[2:7] != line2[2:7]:
                    raise ValueError('TLE satellite identifiers differ')
                parsed = parse_tle_to_dict(line1, line2)
                save_tle_to_db(db, parsed, satellite_name=name)
                count += 1
            except (ValueError, OverflowError, IndexError):
                logger.warning('Invalid TLE for %s', name, exc_info=True)
            except Exception:
                db.rollback()
                logger.exception('Error importing TLE for %s', name)
            i += 3
        db.commit()
        logger.info('Imported %d satellites from group %s', count, group_name)
        return count

    async def fetch_and_import_group(self, group: str, db: Session) -> dict:
        lines = await self.client.fetch_tle_group(group)
        count = await self.import_to_database(lines, db, group)
        return {'group': group, 'satellites_imported': count, 'status': 'success'}

    async def update_satellite(self, norad_id: str, db: Session) -> Optional[dict]:
        lines = await self.client.fetch_satellite_tle(norad_id)
        if not lines or len(lines) < 3:
            return None
        name, line1, line2 = (line.strip() for line in lines[:3])
        if not line1.startswith('1 ') or not line2.startswith('2 ') or line1[2:7] != line2[2:7] or line1[2:7].strip() != norad_id:
            raise ValueError('CelesTrak returned invalid or mismatched TLE data')
        parsed = parse_tle_to_dict(line1, line2)
        save_tle_to_db(db, parsed, satellite_name=name)
        db.commit()
        return {'norad_id': norad_id, 'name': name, 'status': 'updated'}


async def fetch_and_import_group(group: str, db: Session) -> dict:
    async with CelestrakService() as service:
        return await service.fetch_and_import_group(group, db)


async def update_satellite_tle(norad_id: str, db: Session) -> Optional[dict]:
    async with CelestrakService() as service:
        return await service.update_satellite(norad_id, db)
