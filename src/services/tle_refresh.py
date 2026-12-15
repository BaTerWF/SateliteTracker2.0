"""Use cases for scheduled updates of tracked satellites."""
import asyncio
import logging

from src.database import SessionLocal
from src.domain.tle import parse_tle_to_dict
from src.infrastructure.celestrak import CelestrakClient
from src.repositories.tle import TLERepository

logger = logging.getLogger(__name__)


def refresh_tracked(lines: list[str], session_factory=None):
    """Persist matching TLEs in one transaction without expanding the catalog."""
    session_factory = session_factory or SessionLocal
    with session_factory.begin() as db:
        repository = TLERepository(db)
        tracked = repository.tracked_ids()
        rows = []
        for first, second in zip(lines, lines[1:]):
            if not first.startswith('1 ') or not second.startswith('2 '):
                continue
            if first[2:7] != second[2:7] or first[2:7].strip() not in tracked:
                continue
            try:
                row = parse_tle_to_dict(first.strip(), second.strip())
            except (ValueError, OverflowError):
                logger.warning('Skipping malformed TLE for %s', first[2:7])
                continue
            row['satellite_id'] = row.pop('norad_id')
            del row['intl_designator']
            rows.append(row)
        if not rows:
            logger.warning('No matching TLE records for %d tracked satellites', len(tracked))
            return
        added = repository.insert_missing(rows)
        logger.info('TLE refresh matched %d records and added %d', len(rows), added)


async def update_satellite_group(group: str, client_factory=CelestrakClient):
    async with client_factory() as client:
        lines = await client.fetch_tle_group(group)
    await asyncio.to_thread(refresh_tracked, lines)
