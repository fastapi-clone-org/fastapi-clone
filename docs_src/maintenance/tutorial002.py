from fastapi import FastAPI
from fastapi.middleware.maintenance import MaintenanceMiddleware

app = FastAPI()
app.add_middleware(MaintenanceMiddleware, enabled=False)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]
