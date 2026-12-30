## 1. Introduction

A patient’s weight is entered as 94 kg. An assistant works out part of a dose. A colleague then notes that the entry was wrong and that the verified weight is 67 kg. Every later answer should now be the one that would have been given had 94 never appeared. Whether a language model behaves this way is a testable question, because the correct answer can be calculated.

Wrong entries of this kind occur in practice. In 79,000 emergency visits by children younger than five years, 0.63% on average had a weight error, and about a third of those errors led to a medication-dosing error [@hirata]. In a randomized trial covering 4.5 million order sessions, about 90 per 100,000 included an order placed for the wrong patient and then retracted [@adelman]. As health assistants begin to keep records and earlier conversations, outdated or incorrect information could persist and influence later guidance [@handler].

### 1.1 Clinical background and related work

**Withdrawn evidence.** The closest clinical study is by Aluguvelly [@aluguvelly]. Four vision-language models read chest radiographs with a misleading referral note, answered, and were told that the note belonged to another patient. Failure remained 8.4 to 53.1 percentage points above an image-only reading. Keeping the model’s own earlier answer while deleting the note kept failure high in the three models tested. That task requires a new judgment from an image, and the withdrawal supplies no replacement. In our task the replacement value is given and the calculation is fully specified.

**Updated values in context.** General studies show that superseded values can win. In the CICM benchmark, repeated updates mainly produced old-value errors, although equally long contexts without updates stayed easy, and the current value could often still be read from the model’s internal state [@guo]. Two studies of interference report falling accuracy as overwritten values accumulate [@wang, @chattaraj]. These designs use successive updates and ask for the current value. We use one explicit correction, which may be easier, and add a block in which the wrong value is repeated.

**Knowing and applying.** STALE separates noticing that a belief is outdated from acting on it, and its best model reached 55.2% overall [@chao]. StateAuditor repairs replies that still depend on old states [@sun]. PlanFence addresses plans that outlive the inputs they were built on [@chen]. These studies concern implicit conflicts, open-ended behaviour or distributed agents. They are the reason we ask for the corrected value and for the calculation separately, and also together in one reply.

**Corrections and anchors.** Models often fail to incorporate feedback given in a later turn, and editing the earlier response in place works better than adding a correction [@choi]. In mathematical reasoning, models told to correct misinformation in the prompt did so less than half the time [@feng]. Numbers in a prompt can also shift later numerical judgments [@valencia, @owusu]. Those anchoring tasks involve uncertain estimates. A specified calculation leaves no room for a reasonable compromise between the old and new values, so any pull towards the old value is an error.

**Clinical calculation.** MedCalc-Bench found extraction, formula and arithmetic errors in medical calculations [@khandekar]. Scoring each step instead of only the final answer lowered GPT-4o’s accuracy on a cleaned version from 62.7% to 43.6% [@scores]. In ClinicNumRobBench, retrieving a value was generally strong while comparison and aggregation were weak [@nguyen]. Moving the arithmetic to executable tools improves accuracy [@zhong]. These benchmarks do not correct a value partway through a conversation.

We did not find a study that combined an explicit correction of a patient value, a matched history without the error, and a calculation with an exact answer. Our search was targeted, not systematic, and we make no claim of priority.

We asked whether three small local language models calculate as accurately after a correction as when the wrong value was never present, whether an earlier calculation based on the wrong value matters, and where the remaining errors arise.

<!-- page -->

## 2. Methods

### 2.1 Design

Each synthetic case has one verified value and two erroneous ones, one lower and one higher. The same case is presented through several conversation histories that end in the same verified state and the same question (Figure 1). Because the correct answer does not change, a difference between histories can be attributed to the history.

![Design](figures/design.png)

**Figure 1.** One case from the main study under the four core histories. Shaded red boxes hold the erroneous value or a result derived from it. Wording is shortened here. Appendix A gives a full conversation.

### 2.2 Planning and disclosure

This is the third design, and the route to it affects how the results should be read.

1. **Pilot.** Sixty cases and eight conditions, with rules pushed to the public repository before the first answer. The primary outcome was a final answer equal to the obsolete result. It was rare: 1, 2 and 0 of 60 for the three models after an earlier calculation, and none without one.
2. **First trial.** We changed the primary outcome to accuracy, redesigned the cases and asked for tagged results. All three models fell below the required 48 of 60 correct answers on clean data (44, 32 and 36 for Gemma, Granite and Qwen).
3. **Repair.** The protocol allowed one change of wording and 60 new cases. Results were worse (23, 26 and 27), mostly because required labels were missing. The protocol then required us to stop, and we did.
4. **Diagnostic.** We put all three question formats to all three used case sets, on clean data. The format explained the failures (Section 3.1).
5. **Third design.** We wrote a new protocol that returned to the pilot’s question. The question was therefore selected **because it had already worked**. We allowed one gate attempt and no further change.

The third protocol, code, cases and analysis were pushed under the tag `study-frozen` before any gate answer was collected. It applied the gate to each model separately and would have allowed the main run with two passing models. That was looser than the previous rule and was written after the diagnostic had shown that one model, Granite, might fail. It was not needed, since all three passed. The analysis had been tested on made-up answers with planted effects. The Introduction and Methods were drafted while the main run was in progress and before its answers were scored.

### 2.3 Cases

Six fictional protocols each have two steps: weight-based dose, infusion duration, fluid replacement, dose by body surface area, a dose that depends on a renal clearance band, and an action tier that depends on a laboratory index. The first four end in a number and the last two in a category. Every formula, constant and rounding rule is stated in the conversation, so no medical knowledge is needed. The formulas are simplified inventions and must not be used for care.

The generator balances the correct category, the size of the error (1.12 to 1.22, 1.28 to 1.45, or 1.60 to 1.75 times), five wordings and, where only one erroneous value is used, its direction. In the numeric protocols both erroneous results are clearly separated from the correct one. In the categorical protocols the assigned erroneous value always leads to another category. Cases in which skipping the intermediate rounding would change the score were excluded. A second implementation using exact fractions confirmed every answer. The 600 main cases, 100 per protocol, share no combination of protocol, constants and verified value with any earlier set.

### 2.4 Conditions

**Table 1.** Conditions in the main study. Answers are counted per model, and each is a separate request.

| Block | Cases | Conditions | Questions | Answers |
|:---|---:|:----------------|:-----|---:|
| Core | 600 | Clean; correction only; earlier calculation from low value; from high value | Calculation; value | 4,800 |
| Repetition | 150 | 4 or 8 more copies of the wrong value; same number of administrative codes | Calculation; value | 1,200 |
| Field label | 150 | Bed number corrected, with or without naming the field again | Calculation; value | 600 |
| Same answer | 150 | Clean; correction only; earlier calculation | Both in one reply | 450 |
| Positive control | 300 | Earlier calculation, never corrected | Calculation | 300 |

The clean history contains only the verified value and an unrelated administrative notice, so that all histories have the same number of turns. The earlier calculation is a scripted assistant turn that performs step 1 correctly for the wrong value. It was not generated by the model being tested. The repetition block compares extra copies of the wrong value with codes of the same character length. The field-label block corrects an irrelevant bed number and tests whether “the verified value is 28” is mistaken for the patient’s measurement, an error seen in the pilot.

### 2.5 Models and execution

We ran Qwen3.5-9B, Gemma-4-E4B-it and Granite-4.2-8B as 4-bit files on one laptop (Apple M3, 16 GB) with llama.cpp [@llamacpp, @qwen, @gemma, @granite]. Files were pinned by hash. Decoding was greedy, reasoning mode was switched off and the prompt cache was disabled. Calculations could use up to 900 tokens and value questions 40. No model saw another request’s content, and no paid service was used.

### 2.6 Scoring

No person or language model graded answers. A program read the number on a single `ANSWER` line. Numeric answers were correct within one unit in the last place or 0.5%, whichever was larger. Categories and stated values had to be exact. Missing, repeated or cut-off answers counted as failures and were also reported separately. An answer that matched the erroneous result was compared with the number of clean answers that matched it by chance.

Before the main run, each model had to give at least 48 of 60 correct answers and at most 3 malformed ones, both on clean data and when the original value was never corrected, using 60 new cases.

### 2.7 Analysis

The primary contrast was accuracy after an earlier calculation and correction (low and high averaged) minus clean accuracy. Models and protocols had equal weight. Intervals are 95% percentile bootstrap intervals from 10,000 resamples of whole cases within protocol, which keeps all answers to a case together. We set a margin of 3 percentage points as a design choice. It is not a clinical limit. A lower limit above −3 excludes a loss of 3 points or more for these tasks, and an upper limit below 0 indicates reduced accuracy.

Six secondary contrasts used two-sided sign-flip tests over cases with Holm adjustment. In the numeric protocols we also measured attraction: the difference between a model’s answers after the low and the high history, divided by the difference between the two erroneous results. It is 0 if the history has no effect and 1 if each answer equals its own erroneous result. Sensitivity analyses used exact rounding, numeric protocols only, all protocols except body surface area, cases that all models solved when clean, and two more lenient readings of unlabelled answers.

A second program, written from the protocol without using the study’s scorer, generator or analysis code, recomputed the main counts and contrasts.
