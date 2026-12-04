from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.middleware.problem_details import ProblemDetailsMiddleware

app = FastAPI()
app.add_middleware(ProblemDetailsMiddleware)

items = {"foo": "The Foo Wrestlers"}


@app.get("/items/{item_id}")
async def read_item(item_id: Annotated[str, Path(min_length=1)]):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item": items[item_id]}
