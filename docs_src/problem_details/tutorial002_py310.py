from fastapi import FastAPI
from fastapi.middleware.problem_details import ProblemDetailsMiddleware
from pydantic import BaseModel

app = FastAPI()
app.add_middleware(ProblemDetailsMiddleware)


class Item(BaseModel):
    name: str
    price: float


@app.post("/items/")
async def create_item(item: Item):
    return item
