from fastapi import FastAPI, HTTPException
from fastapi.middleware.problem_details import ProblemDetailsMiddleware

app = FastAPI()
app.add_middleware(
    ProblemDetailsMiddleware,
    type_uri="https://example.com/problems/not-found",
)


@app.get("/items/{item_id}")
async def read_item(item_id: str):
    raise HTTPException(status_code=404, detail=f"Item {item_id} was not found")
