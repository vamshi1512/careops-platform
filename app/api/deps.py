from fastapi import Request

from app.core.config import Settings
from app.db.session import get_db_session
from app.services.cache import RedisCache


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_cache(request: Request) -> RedisCache:
    settings = get_settings(request)
    return RedisCache(request.app.state.redis, ttl_seconds=settings.cache_ttl_seconds)


__all__ = ["get_cache", "get_db_session", "get_settings"]
