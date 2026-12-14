# agent-lab

**The Architect Builds Agents:** a cloud solutions architect learning to build AI agents in public, one week at a time.

I've spent 10+ years designing cloud solutions and explaining them to clients. In October 2026 I started writing the code myself, beginning with my first Python script. This repo holds everything I've built so far, in the order I built it, mistakes included. Each week also becomes a video and a LinkedIn post.

Everything runs on a laptop with local models through [Ollama](https://ollama.com/). No paid API keys needed.

## Progress

| Week | Folder | What I built | The idea behind it |
| --- | --- | --- | --- |
| 1 | [`python_first_steps/Week1`](python_first_steps/Week1) | Monthly budget calculator in CUR, compared with a USD income goal | Variables, loops, functions, formatted output |
| 2 | [`python_first_steps/Week2`](python_first_steps/Week2) | Spending report from a CSV file, with a live exchange rate | Files, CSV and JSON, calling a web API |
| 3 | [`first_tests`](first_tests) | First LLM call, then a streaming chat in the terminal with token and cost tracking | Talking to a model through an API |
| 3 | [`week3_structured`](week3_structured) | RFP answers as validated data instead of free text, with tests | Pydantic schemas, validation, retry |
| 3 | [`rfp_drafter`](rfp_drafter) | Drafts structured answers for a whole list of RFP questions | Structured output as a small tool ([README](rfp_drafter/README.md)) |
| 4 | [`week4`](week4) | Cloud cost estimator agent: a hand-written loop with three tools | Tool calling and the agent loop, no framework ([README](week4/README.md)) |
| 5 | [`week5`](week5) | The same tools as an MCP server, an agent that uses it, and a LangGraph version | MCP and what a framework adds |
| 6 | [`week6`](week6) | Q&A over the Kubernetes docs: every sentence cites its source, or it says "I don't know" | Retrieval (RAG), embeddings, honest refusals ([README](week6/README.md)) |
| 7 | [`week7`](week7) | A 20-question benchmark comparing two prompts for the Kubernetes Q&A app | Evaluations, tracing, latency and estimated generation cost ([README](week7/README.md)) |

## Stack

- **Python 3.13** with [uv](https://docs.astral.sh/uv/) for the environment and packages
- **Ollama** with `qwen3:8b` for chat and tools, and `nomic-embed-text` for embeddings
- **`openai`** client pointed at Ollama's OpenAI-compatible API, so moving to a cloud model means changing the address, key and model name only
- **Pydantic** for structured output, **pytest** for tests
- **MCP** Python SDK (v2), **LangGraph** with `langchain-ollama`
- **Chroma** as the vector database (weeks 6 and 7)
- **Langfuse** for optional local tracing, with Python checks and an Ollama judge for evaluation (week 7)

## Set up

Windows and PowerShell; macOS and Linux work the same with `/` in paths.

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Ollama](https://ollama.com/download), then pull the models:

```powershell
ollama pull qwen3:8b
ollama pull nomic-embed-text
```

On a slower laptop, `qwen3:4b` also works, more slowly and less reliably.

2. Clone the repo and install everything (uv fetches Python 3.13 if needed):

```powershell
git clone https://github.com/aialexsun/agent-lab.git
cd agent-lab
uv sync
```

3. Create a `.env` file in the repo root for the shared settings in `config.py` (it's in `.gitignore`):

```
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=qwen3:8b
LLM_PRICE_IN_PER_M=0
LLM_PRICE_OUT_PER_M=0
```

The two price lines are USD per million tokens. Leave them at 0 for a local model; set a provider's prices to see what the same calls would cost in the cloud.

## Run

Weeks 3 and 4 run as modules from the repo root:

```powershell
uv run python -m first_tests.chat
uv run python -m week3_structured.check_reliability
uv run python -m rfp_drafter.rfp
uv run python -m week4.cost_agent
uv run pytest
```

Weeks 1, 2, 5 and 6 run from inside their folder (each line starts from the repo root):

```powershell
cd python_first_steps\Week1; uv run budget.py
cd python_first_steps\Week2; uv run spending.py
cd week5; uv run mcp_agent.py          # or graph_agent.py; uv run mcp dev cost_server.py opens the MCP Inspector
cd week6; uv run ingest.py; uv run ask.py "How do I roll back a Deployment?"
```

Week 6 needs the Kubernetes docs downloaded first; see [week6/README.md](week6/README.md).

Week 7 uses the Week 6 index. From the repo root, try two questions before running the full benchmark:

```powershell
uv run .\week7\run_evals.py --label baseline --only 02 10 --no-trace
```

See [week7/README.md](week7/README.md) to compare both prompts on all 20 questions, enable local tracing and interpret the results.

## Ground rules

- **Learning in the open.** Commits show the real path, including the fixes. The weekly READMEs list what broke and why.
- **Made-up numbers.** Cloud prices in the CSV files are invented for tests. Examples use CUR, a fictional currency.
- **Generic questions only.** No employer, client or internal information. This is a personal project, done on my own time and equipment; views are my own.

## Coming next

- Presales Copilot v1, combining retrieval, tools and evaluations behind a FastAPI service with a Streamlit UI and Docker
- n8n and other no-code tools versus Python
- Prompt injection: attacking my own agent, then defending it
- Deploying an agent to the cloud and measuring what it costs to run

## Follow along

- LinkedIn: [linkedin.com/in/aialexsun](https://www.linkedin.com/in/aialexsun/)
- Video series: [The Architect Builds Agents](https://www.youtube.com/@aialexsun) on YouTube

## Credits

Weeks 6 and 7 use the [Kubernetes documentation](https://kubernetes.io/docs/), © The Kubernetes Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The docs are not stored in this repo.
