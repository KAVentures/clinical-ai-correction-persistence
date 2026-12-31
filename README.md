# Right Value, Wrong Answer

**Clinical calculations by small language models after a patient value is corrected**

Koyar Afrasyab, M.D., Kinvectum AB, Sweden · [Paper (PDF)](PAPER.pdf) · [Text](manuscript/DRAFT.md)

A wrong patient value is entered, used in a calculation and then explicitly corrected. Is the next calculation as accurate as if the error had never happened? This repository holds the paper, protocols, cases, every model answer and the code.

- **Models:** Qwen3.5-9B, Gemma-4-E4B and Granite-4.2-8B, run locally as 4-bit files
- **Material:** invented patients and fictional protocols with exact answers. **Not for clinical use.**
- **Scoring:** by program, without physicians or AI judges

## Main findings

| Finding | Result (95% interval) |
|:---|:---|
| Accuracy after an earlier calculation and a correction, compared with clean data | **−2.9 points** (−4.2 to −1.6). Granite −6.7, Gemma −2.3, Qwen 0.3 |
| Correction alone | 0.8 points (−0.2 to 1.8) |
| Current value stated correctly when asked separately | **9,898 of 9,900** answers, all 7,200 after a correction of that value |
| Stepwise instead of one-line earlier calculation, 200 new cases | **+5.8 points** (3.0 to 8.8). Action tier 10.7, body surface area 1.0 |
| One-line calculation for another patient, no correction | −4.3 points (−7.3 to −1.3) |
| *Exploratory:* loss by type of protocol | Several operations in step 1: −9.3 points (−12.5 to −6.2). One operation: 0.3 (−0.8 to 1.5) |
| *Exploratory:* wrong first step in the action-tier task | 0 of 600 answers without an earlier calculation, **157 of 600** after one. The final tier was still right in 111 |

![Wrong first steps in the action-tier task](manuscript/figures/hidden.png)

**What this does not show.** Adding the worked line to a wrong value and its correction lowered accuracy, nearly all of it in Granite. The design cannot tell whether the line must come from a wrong value or be followed by a correction. The loss rests largely on one model and two protocols. The overall effect differed in two other question formats. The findings do not extend to larger models.

## Study parts

| Part | Cases | Protocol | Answers and results |
|:---|---:|:---|:---|
| Pilot | 60 | [PROTOCOL.md](protocol/PROTOCOL.md) | [results/pilot](results/pilot/REPORT.md) |
| Format B test | 60 | [CONFIRM.md](protocol/CONFIRM.md) | [results/trial](results/trial) |
| Format C test | 60 | [CONFIRM.md](protocol/CONFIRM.md) | [results/repair](results/repair) |
| Format comparison | 180 | descriptive | [results/crossover](results/crossover/README.md) |
| Gate | 60 | [STUDY.md](protocol/STUDY.md) | [results/gate](results/gate) |
| **Main study** | 600 | [STUDY.md](protocol/STUDY.md), tag `study-frozen` | [results/main](results/main) |
| **Follow-up** | 200 | [FOLLOWUP.md](protocol/FOLLOWUP.md), tag `followup-frozen` | [results/followup](results/followup) |
| Analysis of the working | all | exploratory | [results/working.json](results/working.json) |

The protocols, the reports in `results/`, `analysis/FAILURES.md` and `literature/README.md` are dated records and are kept as they were written. The paper calls the question formats A (pilot, gate, main study, follow-up), B and C.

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
uv run python analysis/errors.py
uv run python analysis/working.py && uv run python analysis/recount_working.py
uv run python manuscript/figures.py && uv run python manuscript/build.py && uv run python manuscript/check_numbers.py
```

`recount_working.py` prints three differences of one answer each. The paper explains them in Section 6.

## Collect the answers again

Install the llama.cpp release and the three model files listed in `configs/models.json`. Put the models in `~/.cache/ccp-models` (or set `CCP_MODELS`) and point `CCP_LLAMA_SERVER` at `llama-server`. The repository already contains all answers, so these commands collect nothing until you move `results/gate`, `results/main` and `results/followup` elsewhere. Runs resume where they stopped, and a saved answer whose prompt no longer matches the code stops the run.

```sh
uv run python -m ccp.collect3 gate && uv run python -m ccp.report3 gate
uv run python -m ccp.collect3 main      # about 20 hours on an Apple M3 with 16 GB
uv run python -m ccp.followup run       # about 2 hours
```

## Citation and license

Afrasyab K. *Right Value, Wrong Answer: Clinical Calculations by Small Language Models After a Patient Value Is Corrected.* 2026. https://github.com/KAVentures/clinical-ai-correction-persistence

Code: [MIT](LICENSE). Paper and data: [CC BY 4.0](LICENSE-CC-BY-4.0.md).
