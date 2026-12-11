from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware

app = FastAPI()
app.add_middleware(CacheControlMiddleware)


@app.get("/now/")
async def read_now():
    return {"ok": True}
