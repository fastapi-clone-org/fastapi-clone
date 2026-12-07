from fastapi import FastAPI
from fastapi.middleware.maintenance import MaintenanceMiddleware

app = FastAPI()
app.add_middleware(MaintenanceMiddleware, enabled=True)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]


@app.get("/health")
async def health():
    return {"status": "ok"}
