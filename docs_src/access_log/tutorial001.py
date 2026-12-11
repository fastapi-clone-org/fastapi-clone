from fastapi import FastAPI
from fastapi.middleware.access_log import AccessLogMiddleware

app = FastAPI()
app.add_middleware(AccessLogMiddleware)


@app.get("/items/")
async def read_items():
    return [{"item_id": "Foo"}]
