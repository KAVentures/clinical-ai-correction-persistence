# Right Value, Wrong Answer

**How compact worked examples induce hidden calculation errors in small language models**

Koyar Afrasyab, M.D., Kinvectum AB, Sweden · [Paper (PDF)](PAPER.pdf) · [Text](manuscript/DRAFT.md)

A patient value changes, and an assistant that has already done a calculation is asked to do it again. Does the earlier work make the next calculation less accurate? This repository holds the paper, protocols, cases, every model answer and the code.

- **Models:** six small open models, run locally as 4-bit files: Granite 4.2 8B, Gemma 4 E4B and Qwen 3.5 9B (all parts), OLMo 3 7B, Llama 3.1 8B and Ministral 3 8B (step 1 experiment)
- **Material:** invented patients and fictional protocols with exact answers. **Not for clinical use.**
- **Scoring:** by program. AI read samples of the answers as a check and changed no score. No physician took part

## Main findings

**One earlier line of the form “formula = result” is enough to cause errors, even if it is correct.** It hides the intermediate result, and the models often leave it out as well.

![Failures with and without an earlier compact line](manuscript/figures/steps.png)

| Step 1 experiment, 120 cases, six models | Failed first step (95% interval) |
|:---|:---|
| Compact earlier line compared with none, corrections and updates pooled | **37% → 61%**, +23.6 points (20.5 to 26.8). Above 0 in five of six models |
| The same when the earlier value was correct and only updated | +23.6 points (20.0 to 27.4) |
| The same with a single operation in the first step | −0.6 points (−1.3 to 0.1) |
| Correction only, earlier line with every operation written out | 22% |
| Correction only, compact line with the instruction to write out every operation | **1.4%**, with answers about three times as long |
| Correction only, the model’s own earlier answer | 23%, fewer than with no earlier work |
| *Exploratory:* right final categories that followed a wrong first step | **317 of 565** after a compact line, 153 of 590 without one |

| Main study, 600 cases, three models | Result (95% interval) |
|:---|:---|
| Accuracy after a calculation from a wrong value and its correction | **−2.9 points** (−4.2 to −1.6). Granite −6.7, Gemma −2.3, Qwen 0.3 |
| Correction alone | 0.8 points (−0.2 to 1.8) |
| Current value stated correctly when asked separately | **9,898 of 9,900** answers |

**What this does not show.** The scripted line did harm, but the models’ own earlier answers did not. About half of the additional first-step failures were more than 5% off, and the additional errors in final doses were mostly small. The effect in the main study rests largely on one model and differed in two other question formats. The findings do not extend to larger models or to clinical use.

## Study parts

| Part | Cases | Protocol | Answers and results |
|:---|---:|:---|:---|
| Pilot | 60 | [PROTOCOL.md](protocol/PROTOCOL.md) | [results/pilot](results/pilot/REPORT.md) |
| Format B test | 60 | [CONFIRM.md](protocol/CONFIRM.md) | [results/trial](results/trial) |
| Format C test | 60 | [CONFIRM.md](protocol/CONFIRM.md) | [results/repair](results/repair) |
| Format comparison | 180 | descriptive | [results/crossover](results/crossover/README.md) |
| Gate | 60 | [STUDY.md](protocol/STUDY.md) | [results/gate](results/gate) |
| **Main study** | 600 | [STUDY.md](protocol/STUDY.md), tag `study-frozen` | [results/main](results/main) |
| **Layout test** (follow-up) | 200 | [FOLLOWUP.md](protocol/FOLLOWUP.md), tag `followup-frozen` | [results/followup](results/followup) |
| **Step 1 experiment** | 120 | [STEPS.md](protocol/STEPS.md), tag `steps-frozen` | [results/steps](results/steps) |
| Analysis of the working | main study and follow-up | exploratory | [results/working.json](results/working.json) |

The protocols, the reports in `results/`, `analysis/FAILURES.md` and `literature/README.md` are dated records and are kept as they were written. The paper calls the question formats A (pilot, gate, main study, layout test), B and C.

## Repository

| Folder | Content |
|:---|:---|
| `manuscript/`, `arxiv/` | Source of the paper, tables, figures, LaTeX and the check of numbers in the text |
| `protocol/` | Protocols, committed before the answers they govern |
| `data/` | Synthetic cases. `confirm.jsonl` is an unused case set |
| `results/` | Every answer with its prompt (`.jsonl`), and the analyses. Pilot prompts are rebuilt by the code and checked by hash. `smoke*` are technical tests |
| `src/ccp/` | Case generator, prompts, local runner, scorer and planned analyses |
| `analysis/` | Exploratory analyses and separately written recounts |
| `literature/`, `docs/` | [Evidence map](literature/README.md) and [reference check](docs/REFERENCE_AUDIT.md) |
| `configs/` | Models pinned by revision and hash, and server settings |

## Check the results without running a model

Needs [uv](https://docs.astral.sh/uv/). Building the PDF also needs pandoc and tectonic.

```sh
uv sync && export PYTHONPATH=src
uv run pytest
uv run python -m ccp.report3 main && uv run python analysis/recount.py main --check
uv run python -m ccp.followup analyse && uv run python analysis/recount_followup.py
uv run python -m ccp.steps analyse && uv run python analysis/recount_steps.py
uv run python analysis/explore_steps.py
uv run python analysis/audit_sample.py  # compare 216 masked AI readings with planned scores
uv run python analysis/errors.py
uv run python analysis/working.py && uv run python analysis/recount_working.py
uv run python manuscript/figures.py && uv run python manuscript/build.py && uv run python manuscript/check_numbers.py
```

`recount_working.py` prints three differences of one answer each. The paper explains them in Section 6.

## Collect the answers again

Install the llama.cpp release and the model files listed in `configs/models.json` and `configs/steps.json`. Put the models in `~/.cache/ccp-models` (or set `CCP_MODELS`) and point `CCP_LLAMA_SERVER` at `llama-server`. The repository already contains all answers, so these commands collect nothing until you move `results/gate`, `results/main`, `results/followup` and `results/steps` elsewhere. Runs resume where they stopped, and a saved answer whose prompt no longer matches the code stops the run.

```sh
uv run python -m ccp.collect3 gate && uv run python -m ccp.report3 gate
uv run python -m ccp.collect3 main      # about 20 hours on an Apple M3 with 16 GB
uv run python -m ccp.followup run       # about 2 hours
uv run python -m ccp.steps_queue        # about 12 hours, gate and main run
```

## Citation and license

Afrasyab K. *Right Value, Wrong Answer: How Compact Worked Examples Induce Hidden Calculation Errors in Small Language Models.* 2027. https://github.com/KAVentures/clinical-ai-correction-persistence

Code: [MIT](LICENSE). Paper and data: [CC BY 4.0](LICENSE-CC-BY-4.0.md).
