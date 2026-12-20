"""Small adapters for earlier weeks. Each function returns data for the API."""
import re

from ask import NO_ANSWER, cited, generate, retrieve
from eval_metrics import dollars
from run_evals import observer, update
from week3_structured.structured_call import ask_rfp
from week5.cost_tools import convert_currency, lookup_price, sum_costs


def estimate(quantity: int) -> dict:
    items = [
        {"name": "VM", "quantity": quantity, "unit_price": lookup_price("vm", "medium")},
        {"name": "Postgres", "quantity": 1, "unit_price": lookup_price("postgres", "medium")},
    ]
    total = sum_costs(items)
    return {"items": items, "monthly_usd": total,
            "monthly_cur": convert_currency(total, "USD", "CUR")}


def check_citations(text: str, hits: list[dict]) -> list[dict]:
    if text == NO_ANSWER:
        return []
    numbers = [int(n) for n in re.findall(r"\[(\d+)\]", text)]
    if not numbers or any(n < 1 or n > len(hits) for n in numbers):
        raise ValueError("Answer needs valid [n] citations. Review the model response.")
    return [{"number": n, "url": hit["meta"]["url"]} for n, hit in cited(text, hits)]


def ask_docs(question: str, tracer, rates) -> dict:
    with observer(tracer, "retrieve", input=question) as span:
        hits = retrieve(question)
        update(span, output=[{"url": h["meta"]["url"], "distance": h["distance"]} for h in hits])
    if not hits:
        return {"answer": NO_ANSWER, "sources": [], "generated": False, "hit_count": 0,
                "input_tokens": 0, "output_tokens": 0, "estimated_usd": 0.0}
    with observer(tracer, "answer", input=question) as span:
        answer, incoming, outgoing = generate(question, hits)
        update(span, output=answer)
        sources = check_citations(answer, hits)
    return {"answer": answer, "sources": sources, "generated": True, "hit_count": len(hits),
            "input_tokens": incoming, "output_tokens": outgoing,
            "estimated_usd": dollars(incoming, outgoing, rates)}


def draft(question: str) -> dict:
    result, incoming, outgoing = ask_rfp(question)
    return {"draft": result.model_dump(), "review_required": True,
            "input_tokens": incoming, "output_tokens": outgoing}
