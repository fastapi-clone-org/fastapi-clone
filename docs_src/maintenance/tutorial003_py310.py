from fastapi import FastAPI
from fastapi.middleware.maintenance import MaintenanceMiddleware

app = FastAPI()
app.add_middleware(
    MaintenanceMiddleware,
    enabled=True,
    retry_after=120,
    allow_paths=["/health", "/ready"],
)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/ready")
async def ready():
    return {"ready": True}
