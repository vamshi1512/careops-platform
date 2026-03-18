#!/usr/bin/env bash
set -euo pipefail

MAX_ATTEMPTS="${MAX_ATTEMPTS:-30}"
SLEEP_SECONDS="${SLEEP_SECONDS:-2}"

python - "$MAX_ATTEMPTS" "$SLEEP_SECONDS" <<'PY'
import sys
import time

from redis import Redis
from sqlalchemy import create_engine, text

max_attempts = int(sys.argv[1])
sleep_seconds = int(sys.argv[2])


def wait_for_database() -> None:
    database_url = __import__("os").environ["DATABASE_URL"]
    for attempt in range(1, max_attempts + 1):
        try:
            engine = create_engine(database_url, pool_pre_ping=True, future=True)
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            engine.dispose()
            print("Database is reachable.")
            return
        except Exception as exc:
            print(f"[database] attempt {attempt}/{max_attempts} failed: {exc}")
            time.sleep(sleep_seconds)
    raise SystemExit("Database did not become ready in time.")


def wait_for_redis() -> None:
    redis_url = __import__("os").environ["REDIS_URL"]
    for attempt in range(1, max_attempts + 1):
        try:
            client = Redis.from_url(redis_url, decode_responses=True)
            client.ping()
            client.close()
            print("Redis is reachable.")
            return
        except Exception as exc:
            print(f"[redis] attempt {attempt}/{max_attempts} failed: {exc}")
            time.sleep(sleep_seconds)
    raise SystemExit("Redis did not become ready in time.")


wait_for_database()
wait_for_redis()
PY
