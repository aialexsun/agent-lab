"""Print how close the best chunk is for each test question, to help you pick MAX_DISTANCE."""
from pathlib import Path

from rag_common import embed, get_collection

HERE = Path(__file__).parent


def main() -> None:
    collection = get_collection()
    questions = [q.strip() for q in (HERE / "questions.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
    print("best  4th   question")
    for question in questions:
        found = collection.query(query_embeddings=embed([question], "query"), n_results=4)
        distances = found["distances"][0]
        print(f"{distances[0]:.2f}  {distances[-1]:.2f}  {question}")


if __name__ == "__main__":
    main()
