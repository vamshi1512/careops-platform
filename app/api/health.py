from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.core.metrics import update_dependency_status
from app.services.readiness import check_database, check_redis

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
def live(request: Request) -> dict[str, object]:
    settings = request.app.state.settings
    return {
        "status": "alive",
        "service": settings.app_name,
        "environment": settings.app_env,
        "version": settings.app_version,
    }


@router.get("/ready")
def ready(request: Request) -> JSONResponse:
    db_ready, db_error = check_database(request.app.state.session_factory)
    redis_ready, redis_error = check_redis(request.app.state.redis)

    update_dependency_status("database", db_ready)
    update_dependency_status("redis", redis_ready)

    status_code = 200 if db_ready and redis_ready else 503
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "ready" if status_code == 200 else "degraded",
            "checks": {
                "database": {"ready": db_ready, "error": db_error},
                "redis": {"ready": redis_ready, "error": redis_error},
            },
        },
    )
