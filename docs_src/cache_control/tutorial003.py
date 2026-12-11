from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware

app = FastAPI()
app.add_middleware(CacheControlMiddleware)


@app.post("/items/")
async def create_item():
    return {"ok": True}


@app.get("/private/")
async def read_private():
    from fastapi.responses import JSONResponse

    return JSONResponse(
        {"secret": True}, headers={"Cache-Control": "private, max-age=0"}
    )
