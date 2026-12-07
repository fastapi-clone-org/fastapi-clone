from fastapi import FastAPI, Request
from fastapi.middleware.max_body_size import MaxBodySizeMiddleware

app = FastAPI()
app.add_middleware(MaxBodySizeMiddleware, max_body_bytes=16)


@app.post("/upload/")
async def upload(request: Request):
    body = await request.body()
    return {"bytes": len(body)}
