"""Authenticated WebSocket position updates for a bounded subscription."""
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from src.core.config import settings
from src.database import SessionLocal
from src.models import APIKey
from src.schemas.tle import PositionsQuery
from src.services.tracking import get_positions

router = APIRouter()


def active_key(value):
    with SessionLocal() as db:
        return db.query(APIKey.id).filter_by(key=value, is_active=True).first() is not None


def snapshot(ids):
    with SessionLocal() as db:
        return get_positions(db, ids).model_dump(mode='json')


@router.websocket('/positions/stream')
async def positions_stream(socket: WebSocket):
    origin = socket.headers.get('origin')
    if origin and origin not in settings.CORS_ORIGINS:
        await socket.close(code=1008)
        return
    await socket.accept()
    try:
        message = await asyncio.wait_for(socket.receive_json(), timeout=10)
        if not isinstance(message, dict) or not isinstance(message.get('api_key'), str):
            await socket.close(code=1008)
            return
        if not await run_in_threadpool(active_key, message['api_key']):
            await socket.close(code=1008)
            return
        raw_ids = message.get('norad_ids')
        if not isinstance(raw_ids, list) or not 1 <= len(raw_ids) <= 20000:
            await socket.close(code=1008)
            return
        ids = []
        for start in range(0, len(raw_ids), 1000):
            query = PositionsQuery.model_validate({'norad_ids': raw_ids[start:start + 1000]})
            ids.extend(query.norad_ids)
        ids = list(dict.fromkeys(ids))
        while True:
            if not await run_in_threadpool(active_key, message['api_key']):
                await socket.close(code=1008)
                return
            for start in range(0, len(ids), 1000):
                chunk = ids[start:start + 1000]
                result = await run_in_threadpool(snapshot, chunk)
                result['norad_ids'] = chunk
                result['final_chunk'] = start + 1000 >= len(ids)
                await socket.send_json(result)
            await asyncio.sleep(5)
    except (WebSocketDisconnect, asyncio.TimeoutError, ValidationError, ValueError):
        try:
            await socket.close(code=1008)
        except RuntimeError:
            pass
