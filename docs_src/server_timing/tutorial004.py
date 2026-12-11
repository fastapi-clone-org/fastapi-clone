from fastapi import FastAPI
from fastapi.middleware.server_timing import ServerTimingMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()
app.add_middleware(ServerTimingMiddleware)


@app.get("/query/")
async def read_query():
    return JSONResponse(
        {"ok": True}, headers={"Server-Timing": "db;dur=12.500"}
    )
