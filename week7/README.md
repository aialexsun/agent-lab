# Week 7: Evaluating a RAG application

Would stricter citation instructions make my Kubernetes Q&A app more reliable? I used the [Week 6 application](../week6/README.md) to compare two prompts on the same 20 questions.

Part of [The Architect Builds Agents](../README.md), a cloud architect learning to build AI agents in public.

## What changes between runs

The **baseline** asks for a source number after every sentence. The **candidate** asks for direct support for every factual claim and tells the model to leave out details the retrieved passages cannot support.

For example, if I ask how to roll back a Deployment, I want to know whether the cited page actually explains the rollback. A valid citation number alone tells me very little.

I keep the document snapshot, Chroma index, retrieval settings, models, scoring rubric and pricing assumptions fixed. The prompt is the only intended change.

## How I score an answer

- **14 covered questions.** Python checks required terms or accepted alternatives, at least one expected source page and valid citation numbers.
- **6 refusal questions.** The answer must match the Week 6 refusal text exactly.
- **Model review.** An Ollama judge scores the response from 1 to 5 using the reference and cited passages. I inspect disagreements manually. A correct paraphrase can fail a keyword check.
- **Performance.** The report includes median and p95 answer latency, errors, generation calls, judge coverage and estimated generation cost. Judge time is tracked separately.

## Files

| File | Purpose |
| --- | --- |
| [evals.csv](evals.csv) | Questions, reference answers, term groups and expected source pages |
| [run_evals.py](run_evals.py) | Runs each case, times retrieval and generation, calls the judge and writes the reports |
| [eval_metrics.py](eval_metrics.py) | Checks answers, calculates metrics and compares saved runs |
| [../week6/ask.py](../week6/ask.py) | Shares retrieval and generation with the interactive app |

## Run it locally

Use PowerShell from the repository root. Start Ollama and follow the [Week 6 setup](../week6/README.md) to build the Kubernetes index first. The runner uses the Week 6 `retrieve()` and `generate()` functions. By default, the answer model also serves as the judge. Set `W7_JUDGE_MODEL` in the root `.env` to choose another installed model.

```powershell
uv sync
uv run .\week7\run_evals.py --label baseline --only 02 10 --no-trace
```

This quick check creates its own two-case results folder. Keep it separate from the full comparison.

### Compare both prompts

```powershell
uv run .\week7\run_evals.py --label baseline --no-trace
uv run .\week7\run_evals.py --label candidate --no-trace
```

Copy each full run's directory from its `Saved to` line. Enter the paths without surrounding quotes.

```powershell
$baseline = Read-Host "Full baseline folder"
$candidate = Read-Host "Full candidate folder"
uv run .\week7\run_evals.py --compare $baseline $candidate |
    Tee-Object -FilePath .\week7\results\comparison.md
```

The comparison reads the saved summaries, so it can run again without calling the model. If it reports `Saved run settings must match`, check the two `summary.json` files. Both should contain IDs 01 through 20 and identical settings. A two-case baseline also has a folder name starting with `baseline-`, so check the IDs before repeating an expensive run.

### Optional tracing and cost estimates

For tracing, start [self-hosted Langfuse](https://langfuse.com/self-hosting), install the Python SDK if needed with `uv add langfuse`, and set `LANGFUSE_BASE_URL`, `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` in the root `.env`. Remove `--no-trace` from **both** full runs. Open a trace to see which passages survived retrieval, what the model answered and why the judge gave its score.

For a cloud cost estimate, set `W7_INPUT_USD_PER_M` and `W7_OUTPUT_USD_PER_M` in USD per million tokens. Record the model, date and source in `W7_PRICE_BASIS`. Leave both rates blank to skip pricing. The estimate applies these rates to answer generation only. Embeddings, judge calls, storage and local hardware are excluded.

## Results

Each run writes `summary.json`, `summary.md`, `responses.jsonl` and `costs.csv` under `week7/results/`. I keep raw outputs and credentials local.

| Metric | Baseline | Candidate |
| --- | ---: | ---: |
| Covered cases passing checks | 14/14 | 10/14 |
| Exact refusals | 6/6 | 6/6 |
| Answer errors | 0 | 0 |
| Mean judge score out of 5 | 5.0 | 4.85 |
| Judge scores available | 20/20 | 20/20 |
| Median answer latency ms | 32699 | 31349 |
| P95 answer latency ms | 51343 | 52131 |
| Answer generation calls | 14 | 14 |
| Cost estimates available | 20/20 | 20/20 |
| Estimated generation USD per question | 0.0016396 | 0.0016313 |

I look at changed answers and refusals before deciding which prompt to keep. A higher average judge score can hide a new unsupported answer.

## Credits

The benchmark uses the [Kubernetes documentation](https://kubernetes.io/docs/concepts/workloads/), © The Kubernetes Authors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
