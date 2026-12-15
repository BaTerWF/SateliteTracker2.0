import unittest
from unittest.mock import patch

import httpx
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database import Base
from src.infrastructure.celestrak import CelestrakClient
from src.models import Satellite, TLE_Data
from src.services.celestrak import CelestrakService
from src.services.tle_refresh import update_satellite_group

LINE1 = '1 25544U 98067A   24001.50000000  .00010000  00000-0  18000-3 0  9990'
LINE2 = '2 25544  51.6400 120.0000 0005000  12.0000  34.0000 15.50000000123456'


class TLEComponentsTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.engine = create_engine('sqlite://', poolclass=StaticPool, connect_args={'check_same_thread': False})
        Base.metadata.create_all(self.engine)
        self.sessions = sessionmaker(self.engine)
        self.addCleanup(self.engine.dispose)

    async def test_client_fetch_and_errors(self):
        def handler(request):
            if 'CATNR=404' in str(request.url):
                return httpx.Response(404)
            if 'CATNR=500' in str(request.url):
                return httpx.Response(500)
            return httpx.Response(200, text=f'ISS\n{LINE1}\n{LINE2}\n')

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            async with CelestrakClient(http) as client:
                self.assertEqual(await client.fetch_tle_group('stations'), ['ISS', LINE1, LINE2])
                self.assertIsNone(await client.fetch_satellite_tle('404'))
                with self.assertRaises(httpx.HTTPStatusError):
                    await client.fetch_satellite_tle('500')
            self.assertFalse(http.is_closed)

    async def test_group_import_and_repeated_refresh(self):
        async def handler(request):
            return httpx.Response(200, text=f'ISS\n{LINE1}\n{LINE2}\nOTHER\n{LINE1.replace("25544", "12345")}\n{LINE2.replace("25544", "12345")}\n')

        transport = httpx.MockTransport(handler)
        with self.sessions() as db:
            async with httpx.AsyncClient(transport=transport) as http:
                service = CelestrakService(CelestrakClient(http))
                async with service:
                    result = await service.fetch_and_import_group('stations', db)
                    self.assertEqual(result['satellites_imported'], 2)
                    self.assertEqual((await service.update_satellite('25544', db))['status'], 'updated')
            self.assertEqual(db.query(Satellite).count(), 2)
            self.assertEqual(db.query(TLE_Data).count(), 2)

        with patch('src.services.tle_refresh.SessionLocal', self.sessions):
            # The injected transport is closed by the test after each scheduled call.
            async with httpx.AsyncClient(transport=transport) as http:
                await update_satellite_group('stations', lambda: CelestrakClient(http))
                await update_satellite_group('stations', lambda: CelestrakClient(http))
        with self.sessions() as db:
            self.assertEqual(len(list(db.scalars(select(TLE_Data.id)))), 2)

    async def test_mismatched_or_short_response_is_not_saved(self):
        class FakeClient:
            async def fetch_satellite_tle(self, norad_id):
                return ['ISS', LINE1, LINE2.replace('25544', '12345')]

        with self.sessions() as db:
            service = CelestrakService(FakeClient())
            with self.assertRaises(ValueError):
                await service.update_satellite('25544', db)
            self.assertEqual(db.query(Satellite).count(), 0)

        async with httpx.AsyncClient(transport=httpx.MockTransport(lambda request: httpx.Response(200, text='ISS\n' + LINE1))) as http:
            self.assertIsNone(await CelestrakClient(http).fetch_satellite_tle('25544'))
