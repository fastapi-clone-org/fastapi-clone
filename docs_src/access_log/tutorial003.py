from fastapi import FastAPI
from fastapi.middleware.access_log import AccessLogMiddleware

captured: list[dict[str, object]] = []


def capture_log(record: dict[str, object]) -> None:
    captured.append(record)


app = FastAPI()
app.add_middleware(AccessLogMiddleware, sink=capture_log)


@app.get("/items/")
async def read_items():
    return [{"item_id": "Foo"}]
