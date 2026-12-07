from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware

app = FastAPI()
app.add_middleware(CacheControlMiddleware, max_age=300)


@app.get("/catalog/")
async def read_catalog():
    return [{"sku": "plumbus"}]
