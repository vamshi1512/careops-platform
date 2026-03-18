from fastapi import APIRouter, Request

from app.api.appointments import router as appointments_router
from app.api.health import router as health_router
from app.api.patients import router as patients_router
from app.core.metrics import metrics_response

router = APIRouter()
router.include_router(health_router)
router.include_router(patients_router)
router.include_router(appointments_router)


@router.get("/", tags=["meta"])
def root(request: Request) -> dict[str, object]:
    settings = request.app.state.settings
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "docs_url": "/docs",
    }


@router.get("/metrics", include_in_schema=False)
def metrics() -> object:
    return metrics_response()
