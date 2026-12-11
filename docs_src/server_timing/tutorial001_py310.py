from fastapi import FastAPI
from fastapi.middleware.server_timing import ServerTimingMiddleware

app = FastAPI()
app.add_middleware(ServerTimingMiddleware)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]
