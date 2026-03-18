from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, Info, generate_latest
from starlette.responses import Response

APPLICATION_INFO = Info("careops_application", "Application build and environment metadata")
HTTP_REQUESTS_TOTAL = Counter(
    "careops_http_requests_total",
    "Total number of HTTP requests handled by the API",
    ["method", "path", "status_code"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "careops_http_request_duration_seconds",
    "Duration of HTTP requests",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)
DEPENDENCY_READY = Gauge(
    "careops_dependency_ready",
    "Dependency readiness indicator where 1 is healthy and 0 is unhealthy",
    ["dependency"],
)


def set_application_info(app_name: str, app_env: str, app_version: str) -> None:
    APPLICATION_INFO.info(
        {
            "name": app_name,
            "environment": app_env,
            "version": app_version,
        }
    )


def update_dependency_status(dependency: str, ready: bool) -> None:
    DEPENDENCY_READY.labels(dependency=dependency).set(1 if ready else 0)


def metrics_response() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
