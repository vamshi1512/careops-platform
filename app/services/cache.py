import json
import logging
from typing import Any

from redis import Redis
from redis.exceptions import RedisError

logger = logging.getLogger("careops.cache")


class RedisCache:
    def __init__(self, client: Redis, ttl_seconds: int = 60) -> None:
        self.client = client
        self.ttl_seconds = ttl_seconds

    def get_json(self, key: str) -> Any | None:
        try:
            payload = self.client.get(key)
        except RedisError as exc:
            logger.warning("cache_get_failed", extra={"key": key, "error": str(exc)})
            return None

        if payload is None:
            return None

        if isinstance(payload, bytes):
            payload = payload.decode("utf-8")

        return json.loads(payload)

    def set_json(self, key: str, payload: Any, ttl_seconds: int | None = None) -> None:
        try:
            self.client.set(
                key,
                json.dumps(payload, default=str),
                ex=ttl_seconds or self.ttl_seconds,
            )
        except RedisError as exc:
            logger.warning("cache_set_failed", extra={"key": key, "error": str(exc)})

    def delete(self, *keys: str) -> None:
        if not keys:
            return
        try:
            self.client.delete(*keys)
        except RedisError as exc:
            logger.warning("cache_delete_failed", extra={"keys": list(keys), "error": str(exc)})
