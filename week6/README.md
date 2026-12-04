# Week 6: Document Q&A with citations

Ask a question about Kubernetes workloads and get a short answer where every sentence points to the section of the official docs it came from. If the docs don't cover the question, the system says so instead of guessing.

Part of [The Architect Builds Agents](../README.md): a cloud architect learning to build AI agents in public, one week at a time.

**Stack:** Python, [uv](https://docs.astral.sh/uv/), [Ollama](https://ollama.com/) (runs fully local), [Chroma](https://www.trychroma.com/), the `openai` client pointed at Ollama.

## What it does

```
$ uv run ask.py "How do I roll back a Deployment to an earlier revision?"

To roll back a Deployment to an earlier revision, use `kubectl rollout undo deployment/<name>` to revert to the previous revision [2]. Alternatively, specify a target revision with `--to-revision=<number>` [2]. This action rolls back only the Pod template changes, not other updates like scaling [1]. First, verify the rollout history with `kubectl rollout history` to identify stable revisions [3]. After rollback, check the Deployment status to confirm success [4].

[1] Deployments > Rolling Back a Deployment  (distance 0.16)
    https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-back-a-deployment
```

```
$ uv run ask.py "How do I set up Prometheus to monitor my cluster?"

I don't know based on these documents.
```

## How it works

**Once, when building the index (`ingest.py`)**

1. Read about 40 Markdown pages from the Kubernetes docs (`content/en/docs/concepts/workloads`).
2. Clean them: drop the page settings block and the Hugo template codes, keep the page title.
3. Split each page at its `##` headings, then cut long sections into chunks of up to 1,500 characters with a 200-character overlap.
4. Put `Page title > Section` at the top of each chunk, so a chunk still makes sense on its own.
5. Embed the chunks with `nomic-embed-text` and store them in Chroma with the title, section and a direct link to that section.

**For every question (`ask.py`)**

1. Embed the question and fetch the 4 closest chunks.
2. Drop chunks further than `MAX_DISTANCE` (cosine). Nothing left means no model call: the answer is the fixed refusal.
3. Give the remaining chunks to `qwen3:8b` as numbered sources, with rules: use only the sources, cite `[n]` after every sentence, reply with one exact sentence if the answer isn't there.
4. Print the answer and the sources it actually cited, with links.

Two guards against made-up answers: the distance threshold catches obviously unrelated questions before the model sees them, and the prompt catches the near misses.

## Files

| File | What it does |
| --- | --- |
| `rag_common.py` | Paths, model names, the embedding helper and the Chroma collection |
| `ingest.py` | Docs to chunks to embeddings to Chroma |
| `ask.py` | One question to a cited answer |
| `questions.txt` | 10 test questions: 7 the docs answer, 3 they don't |
| `run_questions.py` | Runs all test questions and writes `results.md` |
| `check_distances.py` | Prints search distances per question, to choose `MAX_DISTANCE` |
| `results.md` | Answers from the last test run, with source links |

## Run it

Requirements: Python 3.12+, uv, Ollama running locally.

```powershell
# from the repo root
uv sync
ollama pull qwen3:8b
ollama pull nomic-embed-text

# get only the workloads docs (sparse clone, outside this repo)
cd ..
git clone --depth 1 --filter=blob:none --sparse https://github.com/kubernetes/website.git k8s-website
cd k8s-website
git sparse-checkout set content/en/docs/concepts/workloads

# copy them into week6/data/workloads
cd ..\agent-lab\week6
New-Item -ItemType Directory data
Copy-Item -Recurse ..\..\k8s-website\content\en\docs\concepts\workloads data\workloads

# build the index, then ask
uv run ingest.py
uv run ask.py "What is the difference between a Deployment and a StatefulSet?"
uv run run_questions.py
```

On macOS or Linux, use `mkdir -p data && cp -r ../../k8s-website/content/en/docs/concepts/workloads data/workloads` for the copy step.

`data/` and `chroma_db/` are not in Git: the docs are linked rather than copied, and the database is rebuilt by `ingest.py` in a few minutes.

## Results

Test set: 10 questions in `questions.txt`. Full answers with source links: [results.md](results.md).

| Group | Passed | Pass means |
| --- | --- | --- |
| Covered by the docs (1-7) | 7 / 7 | Correct answer, every sentence cited, link opens the right section |
| Not covered (8-10) | 3 / 3 | Exact refusal, no invented answer |

Threshold: `MAX_DISTANCE = 0.3`, chosen because there was a clear gap between the groups of questions: 
1-7 - the best cosine distance was 0.14, and worst (4th) was 0.25;
8-10 - the best was 0.35, the worst - 0.43.

## Settings

| Setting | Value | Where |
| --- | --- | --- |
| Chunk size | 1,500 characters, 200 overlap | `ingest.py` |
| Chunks per answer | 4 | `ask.py` (`TOP_K`) |
| Distance threshold | cosine, see Results | `ask.py` (`MAX_DISTANCE`) |
| Chat model | `qwen3:8b`, temperature 0 | `rag_common.py` |
| Embedding model | `nomic-embed-text` with `search_document:` / `search_query:` prefixes | `rag_common.py` |

## Limitations

- Only the workloads section of the docs is indexed, so networking, storage and security questions are refused by design.
- The docs are a snapshot from the day of the clone. Re-run the copy and `ingest.py` to update.
- An 8B local model sometimes skips a citation or cites the wrong number. `results.md` shows every miss as it happened.
- Section links are rebuilt from the heading text (or the heading's custom `{#anchor}`). If the website changes how it makes anchors, a link may land at the top of the page instead of the section.

## Credits

Documentation content: [Kubernetes documentation](https://kubernetes.io/docs/concepts/workloads/), © The Kubernetes Authors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The docs are not included in this repository; answers quote and link to them.
