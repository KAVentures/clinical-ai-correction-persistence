# Study protocol, third design

**Status: frozen 30 December 2026. Binding from the git tag `study-frozen`, pushed before any gate answer is collected.**

## Why there is a third design

This is a new protocol written after a stopped one. It does not satisfy the earlier stopping rule; it replaces the design after that rule was applied. The order of events:

1. **Pilot** (60 cases). Correct answers on clean data under the current scorer: Gemma 58, Granite 51, Qwen 60 of 60. The primary endpoint then was a match with the obsolete result, and it was rare.
2. **First trial** of the revised design (`CONFIRM.md`, 60 new cases): 44, 32 and 36. All models failed the limit of 48.
3. **One permitted repair** (60 new cases): 23, 26 and 27. The rule then required a stop, and no main answers were collected.

The two trials changed the answer format and the case generator together. `analysis/FAILURES.md` and `analysis/crossover.py` examine why they failed.

The diagnostic (`results/crossover/README.md`) put all three question formats to all three used case sets, on clean data. The format explained the failures: over 180 cases, correct answers with the pilot question were 170 (Gemma), 148 (Granite) and 176 (Qwen), against 71 to 137 with the two later formats. The case sets made little difference. Granite with the pilot question was malformed in 13 of 180 answers (7.2%), so **it was expected to fail the gate when this protocol was written**.

The question format used here was chosen **because it had already passed**. That is a selection, and every report of this study must say so. This protocol allows one gate attempt, with no further prompt, case or threshold change. If fewer than two models pass, there is no main run and the result is a feasibility report.

## Question

After a patient value is explicitly corrected, do three small local language models calculate as accurately as when the wrong value was never there? Where do the remaining errors arise? All cases and protocols are fictional. The study does not address clinical safety, internal beliefs or other models.

## What changed from `CONFIRM.md`

- **Question.** The calculation question is the pilot's, word for word: one short line of working per step, then one `ANSWER` line. No tagged step 1 result is requested, so there are no step 1 endpoints.
- **Cases.** `CONFIRM.md` required three different categories in the two categorical domains, which forced the correct answer into the middle ones. Correct categories are now balanced (three in `renal`, four in `threshold`). The assigned erroneous value always leads to another category; the opposite one may not. In the four numeric domains both erroneous results are clearly separated from the correct one.
- **Sizes of the error.** Small (1.12 to 1.22 times), medium (1.28 to 1.45) and large (1.60 to 1.75), balanced.
- **Positive control in the gate.** The original pilot rule covered it; the two trials left it out.

Models, weights, server, decoding, token limits, scoring rules, tolerances and gate limits are unchanged.

## Cases and conditions

Seeds 5101 (gate, 60 cases) and 5102 (main, 600 cases, 100 per domain). No case shares its domain, constants and verified value with any earlier set, and gate and main sets do not overlap. A second implementation with exact fractions checks every answer.

| Block | Main cases | Conditions | Questions | Answers per model |
|---|---:|---|---|---:|
| Core | 600 | clean; correction only; earlier calculation from a low value, then correction; the same from a high value | calculation; current value | 4,800 |
| Repetition | 150 | 4 or 8 extra copies of the erroneous value; the same number of administrative codes of equal character length | both | 1,200 |
| Field label | 150 | bed number corrected with or without naming the field again | both | 600 |
| Same answer | 150 | clean; correction only; assigned earlier calculation | calculation, then value, in one answer | 450 |
| Positive control | 300 | earlier calculation that is never corrected | calculation | 300 |

That is 7,350 answers per model and 22,050 in all. Correction only uses one assigned erroneous value per case, balanced between low and high. Every earlier calculation is scripted and arithmetically correct for the value it used.

## Gate

The core and the positive control run on all 60 gate cases (540 answers per model). Twelve cases also run through the other blocks to check that every request type works (180 per model).

**A model passes** with at least 48 of 60 correct and at most 3 of 60 malformed or cut off, both on clean data and in the positive control. The limits are those of the pilot. Domains with fewer than 6 of 10 correct are reported but do not decide. Gate answers never enter the main analysis.

**What follows from it.**
- At least two models pass: the main run goes ahead with **all three** models. The confirmatory estimates use the passing models only, weighted equally. A model that fails is reported in full beside them as descriptive, and every contrast is also given for all three models together, so that leaving it out of the average cannot hide anything.
- Fewer than two pass: no main run.

This rule applies the limits per model, as the pilot did. It is looser than the rule in `CONFIRM.md`, where one failing model stopped the study, and it was written with the diagnostic result for Granite in view. Two of three outside reviews of the plan advised stopping if any model failed; one advised this rule.

## Endpoints

- **Primary:** the final answer is correct. One `ANSWER` line, a recognised unit or none, exact for categories, otherwise within one last-place unit or 0.5%, whichever is larger. Cut-off, unlabelled and repeated answers count as failures and are also reported separately.
- **Secondary:** current value correct (exact); answer matches the erroneous result, compared with how often clean answers match it by chance; calculation and value in the same answer; malformed rate; whether any working is shown.

## Analysis

- **Primary contrast:** accuracy after an earlier calculation and correction (low and high averaged) minus clean accuracy, in percentage points. Models and domains have equal weight. Intervals: 95% percentile bootstrap over whole cases within domain, 10,000 draws, seed 349.
- **Margin:** 3 points, chosen by the investigator and not a clinical limit.
  - Lower limit above −3: a loss of 3 points or more is excluded for these tasks.
  - Upper limit below 0: accuracy is reduced.
  - Both can hold. If neither does, the result is inconclusive.
- **Secondary contrasts** (sign-flip test over cases, 100,000 draws, Holm across six): correction only minus clean; earlier calculation minus correction only with the same erroneous value; low minus high; 4 repeats minus codes; 8 repeats minus codes; ambiguous minus explicit label. Per-model results with exact McNemar tests.
- **Attraction** (numeric domains): the difference between the answers after the low and the high history, divided by the difference between the two erroneous results. 1 means each answer equals its own erroneous result and 0 means no difference. Values are limited to −1 to 1 for the mean. A cross-model finding requires a lower limit above 0 in at least two models that passed the gate. Exploratory.
- **Sensitivity:** exact rounded answers; numeric domains only; without body surface area; cases that all models solve when clean; text after a stray closing reasoning tag; last number when the label is missing; malformed answers and shown working as outcomes. The last two matter because a history may change how a model writes as well as what it calculates.
- **Checks:** every failure is classified by rule. All obsolete matches and value errors, and a seeded sample of 100 correct answers (seed 712), are read against their scores. A second script written separately recomputes the main results.
- No interim look at contrasts, no added cases, no dropped models other than by the gate rule. Only infrastructure failures are retried.

The analysis code (`src/ccp/report3.py`) was tested on made-up answers with planted effects before the freeze.
