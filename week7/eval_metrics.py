"""Read the rubric, score checks, and render evaluation summaries."""

import csv
import json
import re
from math import ceil
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

WORKLOADS_PATH = "/docs/concepts/workloads/"


def load_cases(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        cases = list(csv.DictReader(file))
    ids = {case["id"] for case in cases}
    if ids != {f"{index:02}" for index in range(1, 21)} or len(cases) != 20:
        raise ValueError("evals.csv must contain IDs 01 through 20 exactly once.")
    if any(case["kind"] not in {"answer", "refuse"} for case in cases):
        raise ValueError("Every case must have kind answer or refuse.")
    return cases


def matches(text, term):
    pattern = r"(?<!\w)" + re.escape(term.strip().casefold()) + r"(?!\w)"
    return bool(re.search(pattern, " ".join(text.casefold().split())))


def evaluate(case, text, hits, cited_sources, refusal):
    if case["kind"] == "refuse":
        return {"pass": text == refusal, "misses": [] if text == refusal else ["exact refusal"]}

    misses = [
        group for group in case["checks"].split(";")
        if not any(matches(text, term) for term in group.split("|"))
    ]
    expected = {page.strip().strip("/") for page in case["source_pages"].split("|")}
    pages = {
        urlsplit(hit["meta"]["url"]).path.removeprefix(WORKLOADS_PATH).strip("/")
        for _, hit in cited_sources
    }
    if not expected.intersection(pages):
        misses.append("expected source page")
    if any(not 1 <= int(n) <= len(hits) for n in re.findall(r"\[(\d+)\]", text)):
        misses.append("invalid citation number")
    return {"pass": bool(text) and text != refusal and not misses, "misses": misses}


def dollars(input_tokens, output_tokens, rates):
    if input_tokens == output_tokens == 0:
        return 0.0
    if rates is None or input_tokens is None or output_tokens is None:
        return None
    return (input_tokens * rates[0] + output_tokens * rates[1]) / 1_000_000


def summarize(rows):
    latency = sorted(r["answer_ms"] for r in rows if r["error"] is None)
    judged = [r["judge_score"] for r in rows if r["judge_score"] is not None]
    costs = [r["estimated_generation_usd"] for r in rows if r["estimated_generation_usd"] is not None]
    covered = [r for r in rows if r["kind"] == "answer"]
    refusals = [r for r in rows if r["kind"] == "refuse"]
    return {
        "covered_checks": f"{sum(r['checks']['pass'] for r in covered)}/{len(covered)}",
        "exact_refusals": f"{sum(r['checks']['pass'] for r in refusals)}/{len(refusals)}",
        "answer_errors": sum(r["error"] is not None for r in rows),
        "judge_mean": round(sum(judged) / len(judged), 2) if judged else None,
        "judge_coverage": f"{len(judged)}/{len(rows)}",
        "median_ms": round(median(latency)) if latency else None,
        "p95_ms": round(latency[ceil(.95 * len(latency)) - 1]) if latency else None,
        "generation_calls": sum(r["generation_called"] for r in rows),
        "cost_coverage": f"{len(costs)}/{len(rows)}",
        "mean_usd_per_question": round(sum(costs) / len(rows), 8) if len(costs) == len(rows) else None,
    }


def table(summaries):
    metrics = [
        ("Covered cases passing checks", "covered_checks"),
        ("Exact refusals", "exact_refusals"),
        ("Answer errors", "answer_errors"),
        ("Mean judge score out of 5", "judge_mean"),
        ("Judge scores available", "judge_coverage"),
        ("Median answer latency ms", "median_ms"),
        ("P95 answer latency ms", "p95_ms"),
        ("Answer generation calls", "generation_calls"),
        ("Cost estimates available", "cost_coverage"),
        ("Estimated generation USD per question", "mean_usd_per_question"),
    ]
    lines = ["| Metric | " + " | ".join(summaries) + " |",
             "| --- | " + " | ".join("---:" for _ in summaries) + " |"]
    for title, key in metrics:
        values = [summary[key] for summary in summaries.values()]
        cells = ["n/a" if value is None else str(value) for value in values]
        lines.append("| " + " | ".join([title, *cells]) + " |")
    return "\n".join(lines)


def compare(baseline, candidate):
    runs = [json.loads((Path(folder) / "summary.json").read_text(encoding="utf-8"))
            for folder in (baseline, candidate)]
    if runs[0]["settings"] != runs[1]["settings"]:
        raise ValueError("Saved run settings must match for a comparison.")
    if [run["variant"] for run in runs] != ["baseline", "candidate"]:
        raise ValueError("Pass the baseline folder first and the candidate folder second.")
    return table({"Baseline": runs[0]["metrics"], "Candidate": runs[1]["metrics"]})
