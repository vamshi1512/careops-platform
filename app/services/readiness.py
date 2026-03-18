import logging

from redis import Redis
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

logger = logging.getLogger("careops.readiness")


def check_database(session_factory: sessionmaker[Session]) -> tuple[bool, str | None]:
    try:
        with session_factory() as session:
            session.execute(text("SELECT 1"))
        return True, None
    except Exception as exc:  # pragma: no cover - defensive fallback
        logger.warning("database_readiness_failed", extra={"error": str(exc)})
        return False, "database unreachable"


def check_redis(redis_client: Redis) -> tuple[bool, str | None]:
    try:
        redis_client.ping()
        return True, None
    except Exception as exc:  # pragma: no cover - defensive fallback
        logger.warning("redis_readiness_failed", extra={"error": str(exc)})
        return False, "redis unreachable"
