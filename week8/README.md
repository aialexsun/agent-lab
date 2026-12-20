# Presales Copilot

I built one local app for three presales tasks. It answers questions from a small set of Kubernetes notes, estimates a sample monthly bill and drafts structured RFP responses for review.

[Back to The Architect Builds Agents](../README.md)

## Two-minute walkthrough

[![Presales Copilot Demo](https://img.youtube.com/vi/N2BAUTzprWw/hqdefault.jpg)](https://youtu.be/N2BAUTzprWw)

▶️ Click the thumbnail to watch the 2-minute demo.

Try a Deployment rollback question, open its citation, then ask about Prometheus setup. Request three medium VMs plus the fixed database. Finish with a generic backup question and inspect the assumptions before using the draft.

## Architecture

![Browser to Streamlit to FastAPI with three task routes and host services](architecture.png)

[Editable diagram](architecture.excalidraw)

The user selects a task. FastAPI validates the input and calls a Python function. The pricing route uses deterministic tools. The other routes use Ollama. Streamlit talks to the API over the Compose network.

## Run locally

From a clean checkout of this repository, start Docker Desktop in Linux container mode and start Ollama on Windows. Run these three commands from the repository root.

```powershell
ollama pull qwen3:8b
ollama pull nomic-embed-text
docker compose -f .\week8\compose.yaml up --build -d
```

Open [the interface](http://127.0.0.1:8501), [API docs](http://127.0.0.1:8000/docs) or [health](http://127.0.0.1:8000/health). The API embeds three small notes on startup. It connects through `host.docker.internal:11434`. This setup targets Docker Desktop and keeps the published ports on loopback. Langfuse and a local .env file are optional.

| Action | Input | Expected behavior |
| --- | --- | --- |
| POST /ask | `{"question":"How do I roll back a Deployment to an earlier revision?"}` | A source link and a numbered citation, or the fixed refusal if evidence is missing |
| POST /estimate | `{"quantity":3}` | Three medium VMs and one medium Postgres database for 290 USD or 2,900 CUR per month |
| POST /rfp | `{"question":"How would you design a backup and restore process?"}` | A draft, confidence, assumptions, risks and a mandatory review flag |

Sample infrastructure prices and the CUR exchange rate are fictional. The [Week 5 tools](../week5/cost_tools.py) perform the arithmetic.

## Evaluation and cost

```powershell
docker compose -f .\week8\compose.yaml exec -T api python -m week8.evaluate
```

Four questions come from the [Week 7 benchmark](../week7/evals.csv). The other checks cover a price calculation, rejection of zero VMs and RFP validation. An unsuccessful check gives a nonzero exit code. This small service test uses deterministic checks. The full Week 7 model judge is a separate experiment.

| Case | Outcome | API ms | Generation USD |
| --- | --- | ---: | ---: |
| 02 | pass | 13061.8 | 0.00079100 |
| 10 | pass | 347.5 | 0.00000000 |
| 14 | complete/completion/finish/successfully | 6878.7 | 0.00054100 |
| 17 | pass | 7886.7 | 0.00061500 |
| estimate | pass | 0.9 | - |
| invalid quantity | pass | - | - |
| RFP | pass | 21001.5 | - |

Passed 6/7 checks. Successful Q&A requests: 4/4.
Median Q&A API time: 7382.7 ms.
Mean Q&A generation USD: 0.00048675.

The runner reports median API time for successful Q&A requests and mean estimated generation cost across four questions if all four costs are available. API timing excludes browser latency. For optional pricing, set both `W7_INPUT_USD_PER_M` and `W7_OUTPUT_USD_PER_M` and record `W7_PRICE_BASIS` in a local root `.env`. A fictional example with 500 input and 100 output tokens at 1 and 3 USD per million costs 0.0008 USD. Embeddings, RFP generation, hardware and storage are outside this metric.

## Inspect a request

Every successful response includes a request ID and elapsed time. Run `docker compose -f .\week8\compose.yaml logs api` and look for the ID. For Langfuse, start the Week 7 stack, set `W8_TRACE=1` plus the two Langfuse project keys in the root `.env`, and run the following command.

```powershell
docker compose --env-file .env -f .\week8\compose.yaml up -d --force-recreate
```

Review `w8-ask`, `w8-estimate` or `w8-rfp` at [local Langfuse](http://localhost:3000). A trace ID identifies the corresponding run. Keep credentials, raw traces and private questions out of Git.

## Stop the application

```powershell
docker compose -f .\week8\compose.yaml down
```

The sample index is disposable. The Week 6 database and separate Langfuse stack live outside these containers.

## Limits and next steps

The three notes cover a narrow slice of Kubernetes. A valid citation number alone cannot prove factual support. RFP drafts require human review. Next I would repeat the benchmark on a larger corpus and compare the results by question.

## Sources

The three sample notes summarize [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), [Jobs](https://kubernetes.io/docs/concepts/workloads/controllers/job/) and [Init Containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/). Adapted and shortened from the Kubernetes documentation, © The Kubernetes Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
