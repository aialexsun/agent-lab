"""Answer a question from the Kubernetes docs and cite the sources."""
import re
import sys

from rag_common import CHAT_MODEL, embed, get_collection, llm

TOP_K = 4              # how many chunks the model gets
MAX_DISTANCE = 0.3     # cosine distance; above this a chunk counts as unrelated. Tune it on your questions.
NO_ANSWER = "I don't know based on these documents."

SYSTEM = (
    "You answer questions about Kubernetes using ONLY the numbered sources you are given. "
    "After every sentence, cite the source number in square brackets, e.g. [2]. "
    f'If the sources do not contain the answer, reply exactly: "{NO_ANSWER}" '
    "Never use outside knowledge. Be concise: at most five sentences."
)


def retrieve(question: str) -> list[dict]:
    """Find the chunks closest in meaning to the question."""
    found = get_collection().query(query_embeddings=embed([question], "query"), n_results=TOP_K)
    hits = [{"text": d, "meta": m, "distance": dist}
            for d, m, dist in zip(found["documents"][0], found["metadatas"][0], found["distances"][0])]
    return [h for h in hits if h["distance"] <= MAX_DISTANCE]


def generate(
    question: str, hits: list[dict], system: str = SYSTEM
) -> tuple[str, int | None, int | None]:
    """Run the existing answer call and return its reported token counts."""
    sources = "\n\n".join(f"[{i}] {h['text']}" for i, h in enumerate(hits, 1))
    reply = llm.chat.completions.create(
        model=CHAT_MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Sources:\n\n{sources}\n\nQuestion: {question}"},
        ],
    )
    text = reply.choices[0].message.content or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()  # drop qwen3's thinking, if shown
    usage = reply.usage
    input_tokens = usage.prompt_tokens if usage is not None else None
    output_tokens = usage.completion_tokens if usage is not None else None
    return text, input_tokens, output_tokens


def answer(question: str) -> tuple[str, list[dict]]:
    """Return (answer text, hits). No relevant chunks means no model call at all."""
    hits = retrieve(question)
    if not hits:
        return NO_ANSWER, []
    text, _, _ = generate(question, hits)
    return text, hits


def cited(text: str, hits: list[dict]) -> list[tuple[int, dict]]:
    """The sources the answer actually refers to, e.g. [1] and [3]."""
    numbers = sorted({int(n) for n in re.findall(r"\[(\d+)\]", text)})
    return [(n, hits[n - 1]) for n in numbers if 1 <= n <= len(hits)]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or input("Question: ")
    text, hits = answer(question)
    print(f"\n{text}\n")
    for n, hit in cited(text, hits):
        meta = hit["meta"]
        print(f"[{n}] {meta['title']} > {meta['section']}  (distance {hit['distance']:.2f})")
        print(f"    {meta['url']}")
