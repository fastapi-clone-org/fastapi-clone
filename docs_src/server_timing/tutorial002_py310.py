from fastapi import FastAPI
from fastapi.middleware.server_timing import ServerTimingMiddleware

app = FastAPI()
app.add_middleware(ServerTimingMiddleware, metric_name="fastapi")


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]
