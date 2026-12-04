"""Run every question in questions.txt and save the answers to results.md."""
from pathlib import Path

from ask import answer, cited

HERE = Path(__file__).parent


def main() -> None:
    questions = [q.strip() for q in (HERE / "questions.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
    lines = ["# Results", ""]
    for i, question in enumerate(questions, 1):
        text, hits = answer(question)
        print(f"{i}. {question}\n   {text[:120]}...")
        lines += [f"## {i}. {question}", "", text, ""]
        for n, hit in cited(text, hits):
            meta = hit["meta"]
            lines.append(f"- [{n}] [{meta['title']} > {meta['section']}]({meta['url']}) (distance {hit['distance']:.2f})")
        lines.append("")
    (HERE / "results.md").write_text("\n".join(lines), encoding="utf-8")
    print("Saved results.md")


if __name__ == "__main__":
    main()
