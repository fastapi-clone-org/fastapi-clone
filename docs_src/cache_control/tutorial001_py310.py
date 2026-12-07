from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware

app = FastAPI()
app.add_middleware(CacheControlMiddleware)


@app.get("/items/")
async def read_items():
    return [{"name": "Plumbus"}]
