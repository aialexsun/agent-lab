"""A network boundary around a tiny, fictional price list."""
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="One-price lab")
UNIT_USD = 60


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    quantity: int = Field(strict=True, ge=1, le=100)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(request: Question):
    return {"quantity": request.quantity, "monthly_usd": request.quantity * UNIT_USD}
