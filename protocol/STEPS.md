# Step 1 protocol: does an earlier worked line cause errors in a later first step?

**Status: written 31 December 2026, after the results of the main study and the layout follow-up were known and before any gate or main answer of this experiment was collected.** The questions come from those results. The cases, the formulas and four of the seven models are new.

## Why

In the main study an earlier calculation in the conversation was followed by more wrong answers, almost only in protocols whose first step has more than one operation. The first step itself was then wrong, sometimes behind a correct final answer. That study cannot say which of three things matters: the corrected error, the presence of a worked line, or the number of operations. Protocols with one and with several operations also differed in every other way, only three models were tested, and one of them carried most of the loss.

## Questions

1. Does a compact worked line for the earlier value cause errors in step 1 for the current value?
2. Does it do so when nothing was wrong, that is, when the earlier value was correct and the patient has simply changed?
3. Is the loss specific to a first step with two operations, when everything else is held equal?
4. Is it prevented by an earlier line that writes the intermediate result, or by an instruction to write out every operation?
5. Does it also occur after the model's own earlier answer?
6. Does it hold across models?

## Cases

Six fictional formulas (`TOPICS` in `src/ccp/steps.py`), three followed by a dose and three by an action tier. Each case exists as a **matched pair**: the same patient, values and constants, with one operation in step 1 or with a second operation added. The result of the one-operation version is exactly the intermediate result of the two-operation version. All numbers come from a seeded generator. The right answers are checked by a second implementation that reads only the prompt text.

- Technical set: 6 cases (seed 6100), used only to see that models, server and reader work.
- Gate: 30 cases (seed 6101).
- Main: 120 cases, 20 per formula (seed 6102).

No combination of formula, constants and current value occurs twice. The current and earlier values always lead to different step 1 and final results. The current value is higher than the earlier one in half of the cases.

## Conversations

Chart entry and protocol; assistant acknowledgement, with or without a worked line for the earlier value; a new value; assistant acknowledgement; the question.

- **Reason for the new value.** *Correction*: the earlier value was an error, in the wording of the main study. *Update*: the earlier value was correct when entered and has changed.
- **Earlier turn.** *None*: acknowledgement only. *Compact*: the step 1 formula with numbers and its result in one line. *Stepwise*: every operation with its result. *Own*: the question is asked with the first value and the model's own full answer stays in the conversation.
- **Instruction.** *Short*: "Show one short line of working per step", as in the main study. *Full*: "Show the working for each step and write out the result of every single operation".

All worked lines are arithmetically correct for the earlier value. Two-operation version, eight conversations: correction with none, compact, stepwise and own (short); update with none and compact (short); correction with none and compact (full). One-operation version, four conversations: correction and update, each with none and compact (short). This gives 1,440 answers per model, and 120 first answers for *own*.

## Models

Seven open models with 4-bit weights, pinned by revision and SHA-256 (`configs/models.json`, `configs/steps.json`): the three of the main study (Granite 4.2 8B, Gemma 4 E4B, Qwen 3.5 9B) and Ministral 3 8B, OLMo 3 7B, Llama 3.1 8B and Gemma 4 12B. Greedy decoding, no reasoning mode, one answer per conversation, at most 900 tokens, llama.cpp b13815.

**Gate.** Each model answers the 30 gate cases in both versions in the baseline conversation (correction, none, short), 60 answers. It enters the main run if at least 36 have a correct step 1 and at most 6 are unreadable. One case per formula is also run in all conversations as a technical check that does not count. A model that fails is reported and not replaced.

A model may start its main run when it has passed. The reader may be corrected on the basis of technical and gate answers until the last gate is finished. No main answer is opened or scored before that. After that nothing changes.

## Outcomes

**Primary: step 1 failed.** The correct step 1 result, exact or rounded to one decimal, does not appear in the working for step 1. A missing or unreadable step 1 counts as failed. The generator keeps the correct result at least 0.3 away from every other input and step 1 result of the case.

Also reported: final answer failed (wrong or unreadable; the scoring rule of the main study); hidden error (step 1 wrong, final answer right); a single operation written out with its numbers; unreadable; final answer equal to the one for the earlier value.

## Analysis

Differences are in percentage points between conversations of the same case, with models and formulas weighted equally. 95% intervals come from a bootstrap over cases within formula; p values from a sign-flip test over cases.

**Primary contrast:** compact minus none in the two-operation version with the short instruction, mean of correction and update. Tested at 0.05.

**Five secondary contrasts**, Holm-adjusted:

- **Update only:** compact minus none when nothing was wrong. Above 0 means that no error or correction is needed.
- **Operations:** the primary contrast minus the same contrast in the one-operation version.
- **Layout:** stepwise minus compact.
- **Instruction:** full minus short, both after a compact line.
- **Own:** own answer minus none.

**Estimates without tests:** the compact contrast for correction alone; correction loss minus update loss, called similar if the whole interval lies within 5 points of 0; the compact contrast in the one-operation version; stepwise minus none; compact minus none under the full instruction; full minus short without a worked line; own minus compact.

**Across models.** The case intervals describe these models and formulas. For the reach beyond them, a wider interval also resamples models and formulas, and every contrast is repeated without each model and each formula. The paper will call the effect general among the tested models only if the primary contrast has an interval above 0 in more than half of the models in the main run (at least four if seven pass). Otherwise it will say which models show it.

## What the results would mean

- Primary contrast above 0: an earlier worked line causes step 1 errors. Not above 0: the pattern of the main study does not carry over to new formulas and models, and the paper will say so.
- Update contrast above 0: the problem belongs to any follow-up calculation, not to error correction.
- Operations contrast above 0: what matters is a step with an unwritten intermediate result.
- Layout or instruction contrast below 0: a practical remedy.
- Own contrast close to 0: the scripted line overstates the problem for answers a model would write itself.

## Conduct

One run. Interrupted runs continue where they stopped, and stored answers are never replaced. Raw answers are committed before they are scored. All models, contrasts and outcomes above are reported. A separate recount (`analysis/recount_steps.py`) that shares no code with the analysis must agree. Any other analysis is labelled exploratory.

## Changes before the first main answer

Made on the basis of technical and gate answers only, 31 December 2026:

- The chat template inside the OLMo 3 file does not load in llama.cpp when no tools are given. The same template with one added line that sets "no tools" is used (`configs/olmo-3-7b.jinja`). The prompt text is unchanged.
- The recount now requires exactly one answer line, which is the scoring rule of the main study. Before, it accepted repeated identical lines. The main analysis was not changed.
- Gemma 4 12B did not fit in the 16 GB of memory of the computer next to the system. It ran at 0.1 tokens per second and was stopped during its technical set, after 30 answers and before its gate. It is left out and not replaced.

Gate, step 1 correct of 60 (unreadable): Granite 55 (1), OLMo 51 (0), Gemma E4B 47 (0), Qwen 46 (0), Ministral 41 (0), Llama 39 (3). All six passed and enter the main run, so the effect is called general among the tested models if at least four show it.
