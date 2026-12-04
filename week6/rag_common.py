"""Shared settings and helpers for the week-6 document Q&A."""
from pathlib import Path

import chromadb
from openai import OpenAI

HERE = Path(__file__).parent
DOCS_DIR = HERE / "data" / "workloads"
DB_DIR = HERE / "chroma_db"
COLLECTION = "k8s_workloads"
DOCS_URL = "https://kubernetes.io/docs/concepts/workloads/"

CHAT_MODEL = "qwen3:8b"
EMBED_MODEL = "nomic-embed-text"

llm = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")  # Ollama ignores the key


def embed(texts: list[str], kind: str) -> list[list[float]]:
    """Turn texts into embeddings. kind is "document" when storing, "query" when searching."""
    prefix = "search_document: " if kind == "document" else "search_query: "
    reply = llm.embeddings.create(model=EMBED_MODEL, input=[prefix + t for t in texts])
    return [item.embedding for item in reply.data]


def get_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
