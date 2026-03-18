import logging
import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request
from redis import Redis
from sqlalchemy.exc import SQLAlchemyError

from app.api.router import router as api_router
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import clear_request_id, set_request_id, setup_logging
from app.core.metrics import (
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_TOTAL,
    set_application_info,
    update_dependency_status,
)
from app.db.session import build_engine, build_session_factory, create_tables
from app.models import Appointment, Patient  # noqa: F401


def initialize_database(settings: Settings, app: FastAPI) -> None:
    logger = logging.getLogger("careops.bootstrap")

    for attempt in range(1, settings.startup_retries + 1):
        try:
            create_tables(app.state.engine)
            update_dependency_status("database", True)
            logger.info("database_initialized", extra={"attempt": attempt})
            return
        except SQLAlchemyError as exc:
            update_dependency_status("database", False)
            logger.warning(
                "database_initialization_retry",
                extra={"attempt": attempt, "error": str(exc)},
            )
            time.sleep(settings.startup_retry_delay)

    logger.error("database_initialization_failed")


def create_app(settings: Settings | None = None, redis_client: Redis | None = None) -> FastAPI:
    settings = settings or get_settings()
    setup_logging(settings.log_level)
    set_application_info(settings.app_name, settings.app_env, settings.app_version)

    engine = build_engine(settings)
    session_factory = build_session_factory(engine)
    redis_instance = redis_client or Redis.from_url(settings.redis_url, decode_responses=True)
    logger = logging.getLogger("careops.app")

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        logger.info(
            "application_start",
            extra={"environment": settings.app_env, "version": settings.app_version},
        )

        if settings.auto_create_tables:
            initialize_database(settings, application)

        try:
            redis_instance.ping()
            update_dependency_status("redis", True)
        except Exception as exc:
            update_dependency_status("redis", False)
            logger.warning("redis_initialization_failed", extra={"error": str(exc)})

        yield

        try:
            redis_instance.close()
        except Exception:
            pass

        engine.dispose()
        logger.info("application_stop")

    app = FastAPI(
        title="CareOps Platform API",
        version=settings.app_version,
        description="Cloud-native healthcare operations simulation API.",
        lifespan=lifespan,
    )

    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.redis = redis_instance

    @app.middleware("http")
    async def request_context_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id
        token = set_request_id(request_id)
        start_time = time.perf_counter()

        try:
            response = await call_next(request)
        except Exception:
            duration = time.perf_counter() - start_time
            route = request.scope.get("route")
            path = getattr(route, "path", request.url.path)
            HTTP_REQUESTS_TOTAL.labels(
                method=request.method,
                path=path,
                status_code="500",
            ).inc()
            HTTP_REQUEST_DURATION_SECONDS.labels(method=request.method, path=path).observe(duration)
            logger.exception(
                "request_failed",
                extra={
                    "method": request.method,
                    "path": path,
                    "status_code": 500,
                    "duration_ms": round(duration * 1000, 2),
                    "client_ip": request.client.host if request.client else None,
                },
            )
            clear_request_id(token)
            raise

        duration = time.perf_counter() - start_time
        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)
        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            path=path,
            status_code=str(response.status_code),
        ).inc()
        HTTP_REQUEST_DURATION_SECONDS.labels(method=request.method, path=path).observe(duration)

        response.headers["X-Request-ID"] = request_id
        logger.info(
            "request_completed",
            extra={
                "method": request.method,
                "path": path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
                "client_ip": request.client.host if request.client else None,
            },
        )
        clear_request_id(token)

        return response

    register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
