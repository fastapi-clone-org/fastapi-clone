from fastapi import FastAPI, Request

app = FastAPI()


@app.get("/plain")
async def read_plain(request: Request):
    return {"headers": "no-trace-middleware"}
