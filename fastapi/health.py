from fastapi.routing import APIRouter

health_router = APIRouter(tags=["health"])


@health_router.get("/health/live", include_in_schema=False)
def liveness() -> dict[str, str]:
    return {"status": "ok"}


@health_router.get("/health/ready", include_in_schema=False)
def readiness() -> dict[str, object]:
    return {"status": "ready", "checks": {"app": "ok"}}
