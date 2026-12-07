from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()
app.add_middleware(CacheControlMiddleware)


@app.post("/items/")
async def create_item():
    return {"ok": True}


@app.get("/private/")
async def read_private():
    return JSONResponse(
        {"secret": True}, headers={"Cache-Control": "private, max-age=0"}
    )
