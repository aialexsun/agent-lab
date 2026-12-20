"""One FastAPI process owns the local index and dispatches three explicit tasks."""
import os
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from openai import OpenAIError
from pydantic import BaseModel, ConfigDict, Field

import ingest
import rag_common
from run_evals import get_tracer, observer, read_rates, update
from week8.copilot import ask_docs, draft, estimate


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=1000)


class Quote(BaseModel):
    model_config = ConfigDict(extra="forbid")
    quantity: int = Field(strict=True, ge=1, le=100)


@asynccontextmanager
async def startup(app: FastAPI):
    # Week 6 defaults to localhost. Inside Docker the model lives on the host.
    rag_common.llm.base_url = os.environ["LLM_BASE_URL"]
    app.state.rates = read_rates()
    app.state.tracer = get_tracer(disabled=os.getenv("W8_TRACE") != "1")
    try:
        ingest.main()
        app.state.chunks = rag_common.get_collection().count()
        if not app.state.chunks:
            raise RuntimeError("The sample index is empty.")
        yield
    finally:
        if app.state.tracer is not None:
            app.state.tracer.flush()


app = FastAPI(title="Presales Copilot", lifespan=startup)


@app.get("/health")
def health():
    return {"status": "ok", "chunks": app.state.chunks,
            "tracing": app.state.tracer is not None}


def measured(task: str, payload: dict, operation, *args) -> dict:
    started = perf_counter()
    request_id = uuid4().hex
    try:
        with observer(app.state.tracer, "w8-" + task, input=payload) as root:
            data = operation(*args)
            update(root, output=data)
            data["trace_id"] = root.trace_id if root is not None else None
    except OpenAIError as error:
        raise HTTPException(503, "Check Ollama and its installed models.") from error
    except ValueError as error:
        raise HTTPException(502, str(error)) from error
    elapsed = round((perf_counter() - started) * 1000, 1)
    print(f"{request_id} {task} {elapsed} ms", flush=True)
    return {**data, "request_id": request_id, "elapsed_ms": elapsed}


@app.post("/ask")
def ask(request: Question):
    return measured("ask", request.model_dump(), ask_docs, request.question,
                    app.state.tracer, app.state.rates)


@app.post("/estimate")
def quote(request: Quote):
    return measured("estimate", request.model_dump(), estimate, request.quantity)


@app.post("/rfp")
def rfp(request: Question):
    return measured("rfp", request.model_dump(), draft, request.question)
