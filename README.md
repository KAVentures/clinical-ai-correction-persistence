# Right Value, Wrong Answer

**Clinical calculations by small language models after a patient value is corrected.** [Paper (PDF)](PAPER.pdf) · [text](manuscript/DRAFT.md)

A wrong patient value is entered, used in a calculation and then explicitly corrected. Is the next calculation as accurate as if the error had never happened? Three small models, 600 synthetic cases, exact answers, no physicians and no AI judges.

- After an earlier calculation from the wrong value and a correction, accuracy fell by **2.9 points** (95% CI 1.6 to 4.2). Granite lost 6.7, Gemma 2.3 and Qwen none.
- The models stated the corrected value in **9,898 of 9,900** answers. All 478 readable wrong core calculations used it. The errors were mostly new arithmetic mistakes.
- In a follow-up on 200 new cases, writing out the steps of the earlier calculation raised accuracy by **5.8 points** (3.0 to 8.8) compared with a one-line version.

- A later, exploratory reading of all answers found **errors that the final answer hid**. In the action-tier task, step 1 was wrong in 0 of 600 answers without an earlier calculation and in 157 of 600 after one. In 111 of those the final tier was still right.
- The loss depends on the question format. In the two failed trials, which used other formats, an earlier calculation raised accuracy.

This is the third design. Two feasibility trials failed and are reported in full. The findings do not extend to larger models or to clinical use.

| Step | Where |
|---|---|
| Pilot | [protocol](protocol/PROTOCOL.md), [report](results/pilot/REPORT.md) |
| Failed trials and diagnostic | [protocol](protocol/CONFIRM.md), [repair result](results/repair/README.md), [failures](analysis/FAILURES.md), [format diagnostic](results/crossover/README.md) |
| Main study (tag `study-frozen`) | [protocol](protocol/STUDY.md), [analysis](results/main/analysis.json) |
| Follow-up (tag `followup-frozen`) | [protocol](protocol/FOLLOWUP.md), [analysis](results/followup/analysis.json) |
| Second look at all answers (exploratory) | [code](analysis/second_look.py), [results](results/second_look.json) |
| Literature | [evidence map](literature/README.md), [reference check](docs/REFERENCE_AUDIT.md) |

- [Protocol and decision rules](protocol/PROTOCOL.md) (committed before any model output existed)
- Fully synthetic patients and fictional protocols. Not for clinical use.
- Scoring is deterministic: no physicians and no AI judges. The scorer never sends anything outside this computer.

## Check the results without running a model
```sh
uv sync && export PYTHONPATH=src
uv run pytest
uv run python -m ccp.report3 main && uv run python analysis/recount.py main --check
uv run python analysis/errors.py
uv run python -m ccp.followup analyse && uv run python analysis/recount_followup.py
uv run python analysis/second_look.py && uv run python analysis/recount_second_look.py
uv run python manuscript/figures.py && uv run python manuscript/build.py && uv run python manuscript/check_numbers.py
```
Building the PDF needs pandoc and tectonic. `./run_study.sh` and `python -m ccp.followup run` collect the answers again, in about 20 hours on an Apple M3.

## Reproduce the pilot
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

## License
Code: [MIT](LICENSE). Paper and data: [CC BY 4.0](LICENSE-CC-BY-4.0.md).
