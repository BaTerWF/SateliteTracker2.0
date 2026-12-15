import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from main import app
from src.services.tracking import cached_position


class ScalingTests(unittest.TestCase):
    def test_position_cache_uses_elements_and_time(self):
        cached_position.cache_clear()
        with patch('src.services.tracking.get_satellite_data', return_value={'latitude': 1}) as calculate:
            self.assertEqual(cached_position('a', 'b', 1), cached_position('a', 'b', 1))
            cached_position('changed', 'b', 1)
            cached_position('a', 'b', 2)
            self.assertEqual(calculate.call_count, 3)
        cached_position.cache_clear()

    def test_websocket_auth_and_subscription(self):
        with patch('src.api.v1.stream.active_key', side_effect=lambda key: key == 'valid'), \
             patch('src.api.v1.stream.snapshot', return_value={'positions': [], 'errors': {}, 'timestamp': 'now'}), \
             TestClient(app) as client:
            with client.websocket_connect('/api/v1/positions/stream') as ws:
                ws.send_json({'api_key': 'valid', 'norad_ids': ['25544']})
                self.assertEqual(ws.receive_json()['timestamp'], 'now')
            with client.websocket_connect('/api/v1/positions/stream') as ws:
                ws.send_json({'api_key': 'wrong', 'norad_ids': ['25544']})
                with self.assertRaises(WebSocketDisconnect):
                    ws.receive_json()
            with client.websocket_connect('/api/v1/positions/stream') as ws:
                ws.send_json({'api_key': 'valid', 'norad_ids': []})
                with self.assertRaises(WebSocketDisconnect):
                    ws.receive_json()
            with self.assertRaises(WebSocketDisconnect):
                with client.websocket_connect('/api/v1/positions/stream', headers={'origin': 'https://evil.example'}):
                    pass

    def test_stream_chunks_large_catalog(self):
        ids = [str(n) for n in range(1200)]
        with patch('src.api.v1.stream.active_key', return_value=True), \
             patch('src.api.v1.stream.snapshot', side_effect=lambda chunk: {'positions': [], 'errors': {}, 'timestamp': 'now'}), \
             TestClient(app) as client:
            with client.websocket_connect('/api/v1/positions/stream') as ws:
                ws.send_json({'api_key': 'valid', 'norad_ids': ids})
                first, second = ws.receive_json(), ws.receive_json()
                self.assertEqual(len(first['norad_ids']), 1000)
                self.assertFalse(first['final_chunk'])
                self.assertEqual(second['norad_ids'], ids[1000:])
                self.assertTrue(second['final_chunk'])

