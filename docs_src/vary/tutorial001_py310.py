from fastapi import FastAPI
from fastapi.middleware.cache_control import CacheControlMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()
app.add_middleware(CacheControlMiddleware)


@app.get("/negotiate/")
async def read_negotiate():
    return JSONResponse({"ok": True}, headers={"Vary": "Accept-Language"})
