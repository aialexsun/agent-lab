"""Run four Week 7 questions and three service checks against the running API."""
from pathlib import Path
from statistics import median

import httpx
from ask import NO_ANSWER
from eval_metrics import evaluate, load_cases
from week3_structured.models import RfpAnswer

CASES = Path(__file__).resolve().parents[1] / "week7" / "evals.csv"


def assess(case: dict, reply: dict) -> dict:
    # Preserve the source numbers in the model's answer, including gaps.
    citations = [(s["number"], {"meta": {"url": s["url"]}}) for s in reply["sources"]]
    return evaluate(case, reply["answer"], range(reply["hit_count"]), citations, NO_ANSWER)


def request(client, path, body, expected=200):
    response = client.post(path, json=body)
    if response.status_code != expected:
        raise ValueError(f"HTTP {response.status_code} {response.text[:160]}")
    return response.json()


def main():
    latencies, costs = [], []
    passed = 0
    cases = [c for c in load_cases(CASES) if c["id"] in {"02", "10", "14", "17"}]
    print("| Case | Outcome | API ms | Generation USD | Request ID |")
    print("| --- | --- | ---: | ---: | --- |")
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=300) as client:
        for case in cases:
            try:
                reply = request(client, "/ask", {"question": case["question"]})
                check = assess(case, reply)
                passed += int(check["pass"])
                latencies.append(reply["elapsed_ms"])
                cost = reply["estimated_usd"]
                if cost is not None:
                    costs.append(cost)
                label = "pass" if check["pass"] else ", ".join(check["misses"]).replace("|", "/")
                amount = "n/a" if cost is None else f"{cost:.8f}"
                print(f"| {case['id']} | {label} | {reply['elapsed_ms']} | {amount} | {reply['request_id']} |")
            except (ValueError, httpx.HTTPError) as error:
                print(f"| {case['id']} | {str(error)[:120]} | - | - | - |")

        for name, path, body, status in [
            ("estimate", "/estimate", {"quantity": 3}, 200),
            ("invalid quantity", "/estimate", {"quantity": 0}, 422),
            ("RFP", "/rfp", {"question": "How would you design a backup and restore process?"}, 200),
        ]:
            try:
                result = request(client, path, body, status)
                if name == "estimate" and (result["monthly_usd"], result["monthly_cur"]) != (290, 2900):
                    raise ValueError("Check the Week 5 unit prices and conversion.")
                if name == "RFP":
                    RfpAnswer.model_validate(result["draft"])
                    if result["review_required"] is not True:
                        raise ValueError("Review flag missing.")
                passed += 1
                print(f"| {name} | pass | {result.get('elapsed_ms', '-')} | - | {result.get('request_id', '-')} |")
            except (ValueError, httpx.HTTPError) as error:
                print(f"| {name} | {str(error)[:120]} | - | - | - |")
    print(f"\nPassed {passed}/7 checks. Successful Q&A requests: {len(latencies)}/4.")
    if latencies:
        print(f"Median Q&A API time: {median(latencies):.1f} ms.")
    print(f"Mean Q&A generation USD: {sum(costs)/4:.8f}." if len(costs) == 4
          else "Mean Q&A generation USD unavailable.")
    if passed != 7:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
