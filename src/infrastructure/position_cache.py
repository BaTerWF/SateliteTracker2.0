"""Shared, short-lived cache for position calculations."""
import hashlib
import json
import logging

import redis
from redis.exceptions import RedisError
from src.core.config import settings

logger = logging.getLogger(__name__)
_client = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=0.3, socket_timeout=0.5) if settings.REDIS_URL else None


def cache_key(first, second, timestamp):
    value = json.dumps([first, second, timestamp.isoformat()], separators=(',', ':'))
    return 'satellite:position:v1:' + hashlib.sha256(value.encode()).hexdigest()


def get_many(keys):
    if not _client or not keys:
        return {}
    try:
        values = _client.mget(keys)
        result = {}
        for key, value in zip(keys, values):
            if value is not None:
                try:
                    result[key] = json.loads(value)
                except (ValueError, TypeError):
                    logger.warning('Invalid cached position')
        return result
    except RedisError:
        logger.warning('Redis unavailable; calculating positions locally', exc_info=True)
        return {}


def set_many(values):
    if not _client or not values:
        return
    try:
        with _client.pipeline(transaction=False) as pipeline:
            for key, value in values.items():
                pipeline.set(key, json.dumps(value, separators=(',', ':')), ex=15)
            pipeline.execute()
    except RedisError:
        logger.warning('Redis unavailable; skipping cache update', exc_info=True)
