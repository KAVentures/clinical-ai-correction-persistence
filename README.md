# Persistence of superseded patient information in LLM clinical calculations

A controlled test of one question: after a patient value has been explicitly invalidated, does it still determine a dependent calculation, and does an earlier calculation in the conversation make that more likely?

**Status:** pilot complete ([report](results/pilot/REPORT.md)). Two post-pilot feasibility trials are complete. [The repaired controls failed](results/repair/README.md), so collection stopped before freezing the [draft main protocol](protocol/CONFIRM.md). The 600 prepared main cases have no model outputs.

- [Protocol and decision rules](protocol/PROTOCOL.md) (committed before any model output existed)
- Fully synthetic patients and fictional protocols. Not for clinical use.
- Scoring is deterministic: no physicians and no AI judges. The scorer never sends anything outside this computer.

## Reproduce
Needs [uv](https://docs.astral.sh/uv/), the llama.cpp release and the three model files pinned by revision and SHA-256 in `configs/models.json`. Put the models in `~/.cache/ccp-models` (or set `CCP_MODELS`) and point `CCP_LLAMA_SERVER` at `llama-server`.

```sh
uv sync
uv run pytest
uv run python -m ccp.generate pilot 60 data/pilot.jsonl
uv run python -m ccp.run --cases data/pilot.jsonl --spec configs/pilot.json --model granite-4.2-8b --out results/pilot
uv run python -m ccp.analyze --cases data/pilot.jsonl --spec short=configs/pilot.json --out results/pilot/summary "results/pilot/*.short.jsonl"
uv run python -m ccp.power
```

Runs resume where they stopped. A stored answer whose prompt no longer matches the code stops the run.

## Layout
`src/ccp`: `domains` (calculators), `generate` (cases), `prompts` (arms and probes), `run` (local runner), `score`, `analyze`, `power`. `configs`: pinned models and run plans. `results`: raw outputs and summaries.
