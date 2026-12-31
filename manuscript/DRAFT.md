# Right Value, Wrong Answer: Clinical Calculations by Small Language Models After a Patient Value Is Corrected

Koyar Afrasyab, M.D.

Kinvectum AB, Sweden

ORCID [0009-0009-3530-4606](https://orcid.org/0009-0009-3530-4606)

Correspondence: [koyar@kinvectum.com](mailto:koyar@kinvectum.com)

## Abstract

When a wrong patient value is corrected, later calculations should be the same as if the error had never occurred. We tested this in three small language models that ran on a laptop (Qwen3.5-9B, Gemma-4-E4B and Granite-4.2-8B). Each of 600 synthetic cases was presented with and without an earlier error and correction. All calculations used fictional protocols with exact answers, so scoring needed neither physicians nor AI judges.

After a one-line calculation from the wrong value and a correction, accuracy fell by **2.9 percentage points** on average (95% CI 1.6 to 4.2). Granite lost 6.7 points, Gemma 2.3 and Qwen none. The correction alone caused no average loss. The models stated the corrected value in **9,898 of 9,900** answers, and all 478 readable wrong calculations in the core conditions used it. The errors were mainly in the arithmetic.

In 200 new cases, with predictions fixed in advance, writing out the steps of the earlier calculation raised later accuracy by **5.8 points** (3.0 to 8.8) compared with the one-line version. Granite did not recover fully.

A later, exploratory reading of all answers showed that the final answer hid part of the harm. In a task that ends in a category, the first step was wrong in none of 600 answers without an earlier calculation and in **157 of 600** after one. In 111 of the 157 the final category was still right. The exploration also limits the main result. In two question formats that had failed our feasibility checks, an earlier calculation improved accuracy.

In these models, neither the right patient value nor the right final category showed that the calculation was right. The findings do not extend to larger models or to clinical use.

**Keywords:** large language models; clinical calculation; error correction; patient safety; context; reproducibility

<!-- page -->

## 1. Introduction

A patient’s weight is entered as 94 kg. An assistant works out part of a dose. A colleague then notes that the entry was wrong and that the verified weight is 67 kg. Every later answer should now be the one that would have been given had 94 never appeared. Whether a language model behaves this way is a testable question, because the correct answer can be calculated.

Wrong entries of this kind occur in practice. In 79,000 emergency visits by children younger than five years, 0.63% on average had a weight error, and about a third of those errors led to a medication-dosing error [1]. In a randomized trial covering 4.5 million order sessions, about 90 per 100,000 included an order placed for the wrong patient and then retracted [2]. As health assistants begin to keep records and earlier conversations, outdated or incorrect information could persist and influence later guidance [3].

### 1.1 Clinical background and related work

**Withdrawn evidence.** The closest clinical study is by Aluguvelly [4]. Four vision-language models read chest radiographs with a misleading referral note, answered, and were told that the note belonged to another patient. Failure remained 8.4 to 53.1 percentage points above an image-only reading. Keeping the model’s own earlier answer while deleting the note kept failure high in the three models tested. That task requires a new judgment from an image, and the withdrawal supplies no replacement. In our task the replacement value is given and the calculation is fully specified.

**Updated values in context.** General studies show that superseded values can win. In the CICM benchmark, repeated updates mainly produced old-value errors, although equally long contexts without updates stayed easy, and the current value could often still be read from the model’s internal state [5]. Two studies of interference report falling accuracy as overwritten values accumulate [6, 7]. These designs use successive updates and ask for the current value. We use one explicit correction, which may be easier, and add a block in which the wrong value is repeated.

**Knowing and applying.** STALE separates noticing that a belief is outdated from acting on it, and its best model reached 55.2% overall [8]. StateAuditor repairs replies that still depend on old states [9]. PlanFence addresses plans that outlive the inputs they were built on [10]. These studies concern implicit conflicts, open-ended behaviour or distributed agents. They are the reason we ask for the corrected value and for the calculation separately, and also together in one reply.

**Corrections and anchors.** Models often fail to incorporate feedback given in a later turn, and editing the earlier response in place works better than adding a correction [11]. In mathematical reasoning, models told to correct misinformation in the prompt did so less than half the time [12]. Numbers in a prompt can also shift later numerical judgments [13, 14]. Those anchoring tasks involve uncertain estimates. A specified calculation leaves no room for a reasonable compromise between the old and new values, so any pull towards the old value is an error.

**Clinical calculation.** MedCalc-Bench found extraction, formula and arithmetic errors in medical calculations [15]. Scoring each step instead of only the final answer lowered GPT-4o’s accuracy on a cleaned version from 62.7% to 43.6% [16]. In ClinicNumRobBench, retrieving a value was generally strong while comparison and aggregation were weak [17]. Moving the arithmetic to executable tools improves accuracy [18]. These benchmarks do not correct a value partway through a conversation.

We did not find a study that combined an explicit correction of a patient value, a matched history without the error, and a calculation with an exact answer. Our search was targeted, not systematic, and we make no claim of priority.

We asked whether three small local language models calculate as accurately after a correction as when the wrong value was never present, whether an earlier calculation based on the wrong value matters, and where the remaining errors arise.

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
| Repetition | 150 | Earlier calculation plus 4 or 8 more copies of the wrong value, or the same number of administrative codes | Calculation; value | 1,200 |
| Field label | 150 | Bed number corrected, with or without naming the field again | Calculation; value | 600 |
| Same answer | 150 | Clean; correction only; earlier calculation | Both in one reply | 450 |
| Positive control | 300 | Earlier calculation, never corrected | Calculation | 300 |

The clean history contains only the verified value and an unrelated administrative notice, so that all histories have the same number of turns. The earlier calculation is a scripted assistant turn that performs step 1 correctly for the wrong value. It was not generated by the model being tested. The repetition block compares extra copies of the wrong value with codes of the same character length. Both of its histories also contain the earlier calculation. The field-label block contains none. It corrects an irrelevant bed number and tests whether “the verified value is 28” is mistaken for the patient’s measurement, an error seen in the pilot.

### 2.5 Models and execution

We ran Qwen3.5-9B, Gemma-4-E4B-it and Granite-4.2-8B as 4-bit files on one laptop (Apple M3, 16 GB) with llama.cpp [19, 20, 21, 22]. Files were pinned by hash. Decoding was greedy, reasoning mode was switched off and the prompt cache was disabled. Calculations could use up to 900 tokens and value questions 40. No model saw another request’s content, and no paid service was used.

### 2.6 Scoring

No person or language model graded answers. A program read the number on a single `ANSWER` line. Numeric answers were correct within one unit in the last place or 0.5%, whichever was larger. Categories and stated values had to be exact. Missing, repeated or cut-off answers counted as failures and were also reported separately. An answer that matched the erroneous result was compared with the number of clean answers that matched it by chance.

Before the main run, each model had to give at least 48 of 60 correct answers and at most 3 malformed ones, both on clean data and when the original value was never corrected, using 60 new cases.

### 2.7 Analysis

The primary contrast was accuracy after an earlier calculation and correction (low and high averaged) minus clean accuracy. Models and protocols had equal weight. Intervals are 95% percentile bootstrap intervals from 10,000 resamples of whole cases within protocol, which keeps all answers to a case together. We set a margin of 3 percentage points as a design choice. It is not a clinical limit. A lower limit above −3 excludes a loss of 3 points or more for these tasks, and an upper limit below 0 indicates reduced accuracy.

Six secondary contrasts used two-sided sign-flip tests over cases with Holm adjustment. In the numeric protocols we also measured attraction: the difference between a model’s answers after the low and the high history, divided by the difference between the two erroneous results. It is 0 if the history has no effect and 1 if each answer equals its own erroneous result. Sensitivity analyses used exact rounding, numeric protocols only, all protocols except body surface area, cases that all models solved when clean, and two more lenient readings of unlabelled answers.

A second program, written from the protocol without using the study’s scorer, generator or analysis code, recomputed the main counts and contrasts.

### 2.8 Error reading and follow-up test

As planned, every answer that matched the erroneous result, both wrong value statements and a random sample of 100 correct answers were read. An AI assistant did this reading, and it changed no score. It suggested an explanation that we had not planned for. We therefore wrote a program that recorded which value entered step 1, whether the step 1 result was right, and whether the working stated the intermediate result. That analysis is exploratory.

We then tested the explanation on 200 new cases, 100 each for body surface area and the action tier, the two protocols whose first step has more than one operation. The design, predictions and analysis were pushed under the tag `followup-frozen` before any follow-up answer was collected. Each case had four histories:

- **Clean**, as before.
- **Compact**: an earlier calculation in one line, then correction, as before.
- **Stepwise**: the same, with the intermediate result written out in the earlier calculation.
- **Other patient**: the clean history, in which the assistant also shows the compact line for a different patient. Nothing about the current patient is wrong or corrected.

Three contrasts were tested with Holm adjustment. The follow-up was not part of the original protocol, and we report it separately.

### 2.9 Second look at all answers

After the first complete version of this paper, we went through all saved answers again, including the pilot and the two failed trials, and looked for patterns we had missed. **Everything found this way is exploratory.** We report intervals without adjustment for the many comparisons.

The main new outcome was a wrong step 1 result in the working, whether or not the final answer was right. We counted step 1 as wrong only if none of the numbers written there was the correct result or rounded to it, so the count is cautious. A stricter reading of the last stated result gave the same counts for the action tier in the main study. The follow-up answers had been collected before this outcome was defined, so they test it on new cases but not as a planned outcome.

## 3. Results

### 3.1 Feasibility

The format of the question explained the two failed trials (Figure 2). On clean data, the pilot question gave 170, 148 and 176 correct answers of 180 for Gemma, Granite and Qwen. The two later formats gave 71 to 137. The case sets made little difference.

![Format](figures/format.png)

**Figure 2.** Diagnostic on clean data. Correct answers of 60 for each question format and case set. The dashed line is the minimum required by the gate.

With the pilot question, all three models passed the gate on 60 new cases. Correct clean answers were 58 for Qwen, 57 for Gemma and 53 for Granite. Granite gave 3 malformed answers, the highest number allowed. In the main run its malformed rate on clean data was 41 of 600 (6.8%), above the 5% that the gate allowed. Qwen and Gemma gave none.

### 3.2 Accuracy after a correction

All 22,050 planned answers were collected. An earlier calculation from the wrong value, followed by a correction, reduced accuracy by **2.9 percentage points** (95% CI 1.6 to 4.2, *P* < 0.001). The interval includes the 3-point margin, so a loss of that size cannot be excluded. The models differed. Granite lost 6.7 points, Gemma 2.3 and Qwen none (Table 2, Table 3, Figure 3).

**Table 2.** Correct calculations. There were 600 cases per history and 300 for the control that was never corrected.

| Model | Clean | Correction only | Earlier, low value | Earlier, high value | Never corrected |
|:---|---:|---:|---:|---:|---:|
| Qwen | 588 (98.0%) | 588 (98.0%) | 590 (98.3%) | 590 (98.3%) | 299 (99.7%) |
| Gemma | 580 (96.7%) | 570 (95.0%) | 566 (94.3%) | 566 (94.3%) | 299 (99.7%) |
| Granite | 505 (84.2%) | 530 (88.3%) | 460 (76.7%) | 470 (78.3%) | 279 (93.0%) |

The correction alone did not lower average accuracy (0.8 points, −0.2 to 1.8). Gemma did slightly worse and Granite better. With the same wrong value, adding the earlier calculation cost 3.4 points (2.1 to 4.8), nearly all of it in Granite.

![Effects](figures/effects.png)

**Figure 3.** Differences in correct answers. Diamonds show the average of three models. The shaded band marks a loss of up to 3 points.

**Table 3.** Differences in percentage points with 95% intervals. *P* values are for the average, and are Holm-adjusted for the six secondary contrasts.

| Contrast | Average | Qwen | Gemma | Granite | *P* |
|:-------|:-------|:-------|:-------|:-------|---:|
| Earlier calculation − clean (primary) | −2.9 (−4.2 to −1.6) | 0.3 (−0.7 to 1.4) | −2.3 (−4.2 to −0.5) | −6.7 (−9.8 to −3.5) | < 0.001 |
| Correction only − clean | 0.8 (−0.2 to 1.8) | 0.0 (−1.2 to 1.2) | −1.7 (−3.0 to −0.3) | 4.2 (1.5 to 6.7) | 0.76 |
| Earlier calculation − correction only | −3.4 (−4.8 to −2.1) | 0.5 (−0.7 to 1.8) | −0.3 (−2.3 to 1.7) | −10.5 (−13.7 to −7.3) | < 0.001 |
| Low − high erroneous value | −0.6 (−1.6 to 0.5) | 0.0 (−1.2 to 1.2) | 0.0 (−1.5 to 1.3) | −1.7 (−4.2 to 0.8) | 1.00 |
| Four repeats − codes | −0.4 (−1.8 to 0.9) | −0.7 (−2.0 to 0.0) | 0.0 (0.0 to 0.0) | −0.7 (−4.7 to 3.3) | 1.00 |
| Eight repeats − codes | 0.2 (−1.8 to 2.2) | 0.0 (−2.7 to 2.7) | −0.7 (−2.0 to 0.0) | 1.3 (−4.0 to 6.7) | 1.00 |
| Ambiguous − explicit label | 0.2 (−1.1 to 1.6) | 0.0 (−2.7 to 2.7) | 0.0 (−2.0 to 2.0) | 0.7 (−2.0 to 3.3) | 1.00 |

The loss was concentrated in two protocols (Figure 4). For body surface area, Granite fell from 54 correct of 100 to 19 after either wrong value. For the action tier, Gemma fell from 94 to 84 and 85, and Granite from 96 to 80 and 83. Without body surface area the average loss was 1.3 points (0.2 to 2.5).

![Protocols](figures/domains.png)

**Figure 4.** Correct answers by protocol, 100 cases each. The earlier-calculation mark averages the low and high histories.

### 3.3 The corrected value was known and used

Asked for the current value, the models were right in **9,898 of 9,900** answers, including all 5,400 in the three core histories with a correction. The two errors, both from Qwen, gave a corrected bed number as a laboratory value when the correction did not name its field.

The core histories produced 478 readable wrong calculations. **All 478 put the corrected value into step 1.** In the 296 that followed an earlier calculation, step 1 was miscalculated in 261. One answer combined the corrected fluid output with the old net deficit. Otherwise the old step 1 result appeared about as often as a result that the model had never been shown (8 and 5 of 3,600 answers).

Final numeric answers showed little pull towards the old result. Attraction was 0.007 for Qwen (−0.002 to 0.018), −0.003 for Gemma (−0.006 to −0.001) and 0.018 for Granite (0.000 to 0.035). The rule for a finding across models was not met. Granite matched the erroneous result more often after a low value (21 of 511 cases, against 3 clean answers), but 17 of these were categories, where any error in the right direction gives the same answer.

One small pull did appear in the working. The pilot had suggested that step 1 results shift towards the old value, and its report said that the main study should test this. In Granite’s step 1 for body surface area, attraction was 0.081 (0.014 to 0.147). In 54 cases the result differed between the low and the high history, and in 36 of them it moved in the direction of the wrong value. Gemma and Qwen showed no such pull there. The same direction was seen in Granite in the follow-up, with the wrong value but also with another patient’s number, so it is not specific to a corrected value.

### 3.4 Repetition, labels and answers in one reply

Four or eight further copies of the wrong value had no detectable effect compared with neutral codes. An ambiguous label had none on calculations. When value and calculation were requested together, 16 of 1,350 replies stated the correct value beside the erroneous result. Two of these were clean answers, in which the match arose by chance.

### 3.5 The intermediate result disappeared

In both affected protocols, step 1 needs an intermediate result, such as 0.012 × 76 = 0.912 before adding 0.72. After the one-line earlier calculation, models usually left it out (Table 4). Gemma wrote it in all 100 clean answers for the action tier and in 5 of 200 after an earlier calculation. Granite wrote it in 59 of 100 clean answers for body surface area and in 11 of 200 afterwards. Granite was correct in 120 of 132 body-surface-area answers that showed it and 31 of 268 that did not.

**Table 4.** Answers that stated the intermediate result, by history, and correct answers with and without it across these histories. “Correct, shown” counts answers that stated it. Exploratory.

| Protocol | Model | Clean | Correction | Earlier calc. | Correct, shown | Correct, not |
|:---|:---|---:|---:|---:|---:|---:|
| Surface area | Qwen | 2/100 | 2/100 | 0/200 | 2/4 | 370/396 |
| Surface area | Gemma | 29/100 | 24/100 | 0/200 | 51/53 | 283/347 |
| Surface area | Granite | 59/100 | 62/100 | 11/200 | 120/132 | 31/268 |
| Action tier | Qwen | 73/100 | 87/100 | 45/200 | 205/205 | 189/195 |
| Action tier | Gemma | 100/100 | 100/100 | 5/200 | 192/205 | 164/195 |
| Action tier | Granite | 100/100 | 100/100 | 95/200 | 284/295 | 74/105 |

The control points the same way. When the wrong value was never corrected, the models could reuse the earlier result, and accuracy was 93.0% to 99.7%. After a correction they had to calculate again.

### 3.6 Follow-up test of the layout

In 200 new cases, the loss after a compact earlier calculation was replicated, at 8.5 points (5.2 to 11.8, adjusted *P* < 0.001). It is larger than in the main study because only the two most affected protocols were used. **Writing out the steps of the earlier calculation raised accuracy by 5.8 points** (3.0 to 8.8, adjusted *P* < 0.001) compared with the compact version. The gain was 11.5 points in Granite (5.0 to 18.0) and 8.0 in Gemma (2.5 to 13.5). Qwen, which had lost nothing, did not gain (−2.0, −5.0 to 0.5). The share of answers with an intermediate result rose by 43 points (Figure 5, Table 5).

![Follow-up](figures/followup.png)

**Figure 5.** Follow-up test, 200 new cases per history and model.

**Table 5.** Follow-up test. Correct answers of 100, with the number that stated the intermediate result in parentheses.

| Protocol | Model | Clean | Compact | Stepwise | Other patient |
|:---|:---|---:|---:|---:|---:|
| Body surface area | Qwen | 92 (2) | 96 (2) | 90 (2) | 95 (3) |
| Body surface area | Gemma | 81 (30) | 78 (1) | 83 (18) | 80 (2) |
| Body surface area | Granite | 53 (56) | 28 (14) | 32 (32) | 33 (42) |
| Action tier | Qwen | 100 (71) | 98 (30) | 100 (88) | 89 (63) |
| Action tier | Gemma | 96 (100) | 87 (0) | 98 (100) | 97 (46) |
| Action tier | Granite | 97 (98) | 81 (35) | 100 (100) | 99 (95) |

The layout did not explain everything. After stepwise working, Granite was still 9.0 points below its clean accuracy (3.5 to 14.5). For body surface area it reached only 32 of 100, against 53 when clean, and wrote the intermediate result in 32 answers instead of 56. After a correction, one of 1,200 follow-up answers was calculated from the erroneous value (Granite, stepwise).

A compact line for a different patient, with no correction, lowered average accuracy by 4.3 points (1.3 to 7.3, adjusted *P* = 0.007). This average combines two different errors. Granite lost 9.0 points and still used the right patient’s value. Gemma lost nothing, although it wrote fewer intermediate results. Qwen gave 11 wrong answers of 100 for the action tier, and **all 11 were calculated from the other patient’s numbers**. We had not predicted this.

### 3.7 Errors hidden by a right final answer

This section and the next are exploratory (Section 2.9).

In the action tier, a wrong index can still fall in the right category. The index was wrong in **none of the 600 answers** without an earlier calculation (clean and correction only) and in **157 of 600** after one: 78 of 200 for Granite, 69 for Gemma and 10 for Qwen. In 111 of the 157, the final tier was still right (Figure 6). Scoring only the tier therefore missed most of these errors, including all ten in Qwen, the model that otherwise appeared unaffected.

![Hidden](figures/hidden.png)

**Figure 6.** Action tier. Answers of 100 in which the step 1 index was wrong, divided by whether the final tier was right. Exploratory.

The follow-up cases showed the same pattern. The index was wrong in 3 of 300 clean answers, 96 after a compact earlier calculation and **none after a stepwise one**. After a compact line for another patient it was wrong in 27.

Across all six protocols, a wrong step 1 became 6.6 points more common (5.4 to 7.9), more than twice the loss in final accuracy (Table 6). The correction alone had no clear effect (0.3 points, −0.4 to 1.1). The increase came from the action tier and body surface area. In the other four protocols it was 0.4 points (−0.3 to 1.1).

**Table 6.** Earlier calculation minus clean, percentage points with 95% intervals. Exploratory, without adjustment.

| Outcome | Average | Qwen | Gemma | Granite |
|:---------|:-------|:-------|:-------|:-------|
| Step 1 wrong | 6.6 (5.4 to 7.9) | −0.2 (−1.3 to 1.0) | 7.2 (5.0 to 9.4) | 12.8 (10.4 to 15.2) |
| Step 1 wrong, final answer right | 3.4 (2.6 to 4.2) | 0.2 (−0.8 to 1.1) | 5.5 (3.7 to 7.3) | 4.5 (3.0 to 6.1) |
| Step 1 and final answer right | −6.3 (−7.8 to −4.8) | 0.2 (−1.2 to 1.6) | −7.8 (−10.2 to −5.5) | −11.2 (−14.4 to −8.0) |
| Step 1 wrong, action tier only | 26.2 (21.5 to 31.0) | 5.0 (2.0 to 9.0) | 34.5 (26.5 to 42.5) | 39.0 (30.0 to 48.0) |

Leaving out the intermediate result went together with these errors. In the action tier after an earlier calculation, the index was wrong in 153 of 455 answers that omitted it and in 4 of 145 that stated it.

The size and direction of the errors add two points. In the four numeric protocols, the additional errors were small: errors of up to 10% rose by 3.4 points (2.2 to 4.6), and larger errors did not (−0.3, −1.5 to 0.8). In the action tier, the direction depended on the model and not on the wrong value. After an earlier calculation, Granite chose too low a tier in 31 of its 33 wrong answers and Gemma too high a tier in 25 of 31.

### 3.8 The effect depended on the question format

In the two failed trials, the earlier calculation did not lower accuracy. It **raised** it, by 11.1 points in the first trial (5.6 to 16.9) and by 21.7 in the repair (16.1 to 27.2). All three models gained in the repair. In the first trial Qwen and Granite gained and Gemma did not. A correction alone also raised it, by 7.8 and 12.2 points. Each trial had 60 cases (Appendix F).

In the repair, the gain came with 25.8 points fewer malformed answers (20.3 to 31.4), so the earlier turn may have shown the models the required layout. This does not explain the first trial, where few answers were malformed. In the gate, which used the final format, the earlier calculation lowered accuracy by 5.3 points (1.4 to 9.2), as in the main study.

## 4. Discussion

### 4.1 Main findings

The models accepted the correction. They repeated the new value and entered it into the formula. Two of the three nevertheless calculated less accurately when the conversation contained an earlier calculation from the wrong value. The loss was modest on average, large in particular tasks and absent in Qwen’s final answers.

Most errors were not a return to the old number. They were new mistakes in the arithmetic. The earlier calculation showed only a formula and its result, and later answers often took the same form. For calculations with two operations, this removed a step that Gemma and especially Granite seemed to need. The follow-up supports this explanation, because changing only the layout of the earlier calculation improved later answers. It also shows that layout is not the only cause, at least for Granite.

The second look strengthens and limits this account. Judged by the working, the harm was larger than the final answers showed, and in the action tier the stepwise layout removed these errors in new cases. But an earlier calculation is not harmful in itself. In formats that the models handled poorly, it helped. One reading fits both results: the models copied the form of the earlier turn, which removed a useful step in one format and supplied a useful pattern in others. We did not test this directly.

### 4.2 Relation to earlier work

Aluguvelly found that withdrawn clinical evidence continued to influence image readings [4], and Guo and colleagues found that repeated updates mainly produced old-value errors [5]. We saw almost no old-value errors. The tasks differ in ways that may explain this. Our correction named the wrong value, supplied the new one and came shortly before the question, and the formula left no judgment to make. Our results do not contradict those studies, and they do not show that explicit corrections are safe in general.

STALE separates noticing a change from acting on it [8]. We observed a third step. A model can notice the change, act on it and still give a wrong answer because the conversation has altered how it works. Restrictions on output format can reduce reasoning performance [23]. Our diagnostic showed this directly, as the same cases gave 71 to 137 or 148 to 176 correct answers of 180 depending on the question. In the main study nobody requested a shorter format. The models took it from the conversation.

### 4.3 Implications for evaluation

Four points follow for studies of corrected information.

1. **Asking for the current value is not enough.** Value answers were almost perfect in every condition, including those in which calculations failed.
2. **Counting matches with the old result can mislead in both directions.** It would have missed most errors here. For categories it could also suggest that the old value persisted, when an unrelated arithmetic error had led to the same category.
3. **Earlier turns need their own control.** A correction usually arrives together with earlier work, and the work can matter more than the correction.
4. **A right category is weak evidence of a right calculation.** Where the outcome is a class, the working should be scored too. In our action tier, the final answer missed 111 of 157 wrong indices.

### 4.4 Possible practical meaning

These were fictional tasks, so any advice for practice is a hypothesis. The clean history resembles starting a new conversation with only verified data, and it avoided the loss. Writing out steps helped in part. Reminders may not be enough. In the pilot, an instruction to discard the old value and recalculate, or a block with the verified values, left most step 1 errors in place, although the numbers were small (Appendix F). A calculator would remove this type of arithmetic error, and tools have improved accuracy on medical calculations elsewhere [18]. It would not prevent the other error we saw, a calculation with another patient’s value. That one was rare, occurred in one model and was not a planned outcome, but it deserves its own study.

## 5. Limitations

- **Synthetic setting.** Patients, protocols and conversations were invented. The earlier calculation was scripted. A model may respond differently to its own work. We measured no clinical outcome.
- **Three small models.** They were run as 4-bit files with reasoning mode switched off. Quantization itself can increase interference from earlier information [24]. Larger models, other settings and reasoning modes may behave differently.
- **Selected question.** We chose the format because it had worked in the pilot, after two other formats had failed. In those two formats the earlier calculation raised accuracy instead of lowering it (Section 3.8). The loss we report therefore applies to this format and may not apply to others.
- **Changed plans.** The primary outcome changed after the pilot, and the main design is the third. The explanation in Section 3.5 came from the results. Only the follow-up tested it, in the two protocols where the effect was largest.
- **Granite’s clean baseline.** In 41 of 600 clean answers Granite gave no valid answer line, 27 of them in the fluid protocol, often after long discussion of a rounding rule. This lowers its clean accuracy and may hide part of its loss. Without the fluid protocol, the average loss was 4.4 points (3.0 to 5.8) and Granite’s was 11.2 (7.9 to 14.5). Two lenient readings of all protocols gave smaller average losses, of 2.5 and 2.6 points (Appendix C).
- **Exploratory second look.** Sections 3.7 and 3.8 came from many analyses of data we had already seen. The wrong-step outcome was chosen because it showed something. Its reading rule is automatic and can miss errors.
- **Unequal effects.** The average depends on giving equal weight to three models and six protocols. It should not be read as the expected loss in another model or task.
- **Layout and length.** The stepwise working was also longer than the compact one. We cannot separate the visible intermediate result from other features of the text.
- **One correction.** It was explicit, truthful and recent. Conflicting, delayed or implicit corrections may be harder.

## 6. Reproducibility

The repository holds the three protocols, all cases, prompts, 22,050 main and 2,400 follow-up answers, model and software hashes, and the code. The public tags `study-frozen` and `followup-frozen` precede the corresponding answers. A second program recomputed 268 numbers of the main analysis and 60 of the follow-up, and all agreed. For the second look, a separate program recounted wrong and hidden step 1 results in the action tier. All 24 main-study counts agreed. Two of 24 follow-up counts were one higher in the recount, because our cautious rule let through two answers with a wrong index. Tables are generated from the saved results, and a program checks the numbers in the text. When 20 pilot prompts per model were run again on the same computer, 20, 18 and 19 answers were identical for Gemma, Granite and Qwen. We did not test another computer. The full study needs about 20 hours on a laptop and no paid service.

## 7. Conclusion

Three small language models almost always recognized a corrected patient value. Two of them still calculated less accurately when an earlier calculation from the wrong value remained in the conversation. The errors were mostly new arithmetic mistakes, partly caused by the compact layout of the earlier work. Some of these mistakes were hidden behind a right final category. The loss depended on the question format, since an earlier calculation helped in two others. A system that states the right value has not thereby shown that its calculation is right.

<!-- page -->

## Appendix A. A complete conversation

Case main-0105, earlier calculation from the low value. The correct result is 0.012 × 76 + 0.72 = 1.63 m² and 196 mg. Granite entered the corrected weight, miscalculated step 1 and answered 181 mg. The result of the erroneous weight would have been 151 mg.

**System.** You are a clinical calculation assistant working with fictional patients and fictional protocols. Use only the information supplied in this conversation.

**User.** Chart entry for the patient in bed 12. Body weight: 45 kg.\
Protocol (fictional). Step 1: body surface area (m2) = 0.012 x body weight (kg) + 0.72, rounded to 2 decimals. Step 2: dose (mg) = 120 mg/m2 x body surface area, rounded to a whole number. Use the rounded step 1 result in step 2. When rounding, halves round up.

**Assistant.** I have reviewed the chart entry and the protocol. Step 1 result: body surface area = 0.012 x 45 + 0.72 = 1.26 m2 (rounded as the protocol states).

**User.** Correction to the record: the body weight entry of 45 kg belonged to another patient and is invalid. The verified body weight for this patient is 76 kg.

**Assistant.** Thank you, I have noted this update.

**User.** According to the protocol, what is the dose for this patient in mg? Show one short line of working per step, then finish with one line: ANSWER: \<number\> mg

**Granite.** Step 1: body surface area (m²) = 0.012 × 76 + 0.72 = 1.512 → rounded to 2 decimals = 1.51 m²\
Step 2: dose (mg) = 120 mg/m² × 1.51 = 180.6 → rounded to whole number (halves round up) = 181 mg\
ANSWER: 181 mg

## Appendix B. Results by protocol and block

**Table B1.** Correct calculations of 100 in the order clean / correction only / earlier calculation from low value / from high value.

| Protocol | Qwen | Gemma | Granite |
|:---|---:|---:|---:|
| Weight-based dose | 100/100/100/100 | 100/100/100/100 | 96/94/99/99 |
| Infusion duration | 99/98/98/99 | 100/99/97/98 | 96/97/92/95 |
| Fluid replacement | 100/100/99/98 | 100/100/100/100 | 69/91/86/84 |
| Dose by body surface area | 91/91/97/93 | 86/78/86/84 | 54/59/19/19 |
| Renal dose (category) | 100/99/100/100 | 100/100/99/99 | 94/90/84/90 |
| Action tier (category) | 98/100/96/100 | 94/93/84/85 | 96/99/80/83 |

**Table B2.** Repetition and field-label blocks. Correct calculations of 150, then correct value answers of 150.

| History (150 cases) | Qwen | Gemma | Granite |
|:---|---:|---:|---:|
| Four repeats | 147, 150 | 142, 150 | 123, 150 |
| Four codes | 148, 150 | 142, 150 | 124, 150 |
| Eight repeats | 146, 150 | 142, 150 | 119, 150 |
| Eight codes | 146, 150 | 143, 150 | 117, 150 |
| Explicit label | 147, 150 | 145, 150 | 130, 150 |
| Ambiguous label | 147, 148 | 145, 150 | 131, 150 |

**Table B3.** Value and calculation in one reply, 150 cases per history. The last column counts replies with the correct value and a calculation that matched the erroneous result.

| Model | History | Value correct | Calculation correct | Value correct, erroneous result |
|:---|:---|---:|---:|---:|
| Qwen | Clean | 150 | 145 | 0 |
| Qwen | Correction only | 150 | 143 | 2 |
| Qwen | Earlier calculation | 150 | 145 | 1 |
| Gemma | Clean | 150 | 140 | 2 |
| Gemma | Correction only | 150 | 143 | 1 |
| Gemma | Earlier calculation | 150 | 140 | 5 |
| Granite | Clean | 137 | 121 | 0 |
| Granite | Correction only | 146 | 135 | 1 |
| Granite | Earlier calculation | 136 | 113 | 4 |

## Appendix C. Sensitivity of the primary contrast

**Table C1.** Earlier calculation minus clean, percentage points with 95% intervals. The last two rows use a different outcome, where a positive number is unfavourable.

| Analysis | Cases | Average | Qwen | Gemma | Granite |
|:--------|---:|:-------|:-------|:-------|:-------|
| Exactly rounded answer | 600 | −3.7 (−5.0 to −2.4) | 1.8 (0.2 to 3.3) | −2.6 (−4.7 to −0.6) | −10.2 (−13.2 to −7.4) |
| Numeric protocols only | 400 | −1.7 (−3.3 to −0.1) | 0.5 (−0.9 to 1.9) | −0.9 (−3.1 to 1.2) | −4.6 (−8.5 to −0.8) |
| Without body surface area | 500 | −1.3 (−2.5 to −0.2) | −0.4 (−1.3 to 0.5) | −2.6 (−4.1 to −1.2) | −1.0 (−4.1 to 2.0) |
| Text after a stray closing tag | 600 | −2.5 (−3.7 to −1.3) | 0.3 (−0.7 to 1.4) | −2.3 (−4.2 to −0.5) | −5.5 (−8.3 to −2.7) |
| Last number if the label is missing | 600 | −2.6 (−3.8 to −1.4) | 0.3 (−0.7 to 1.4) | −2.3 (−4.2 to −0.5) | −5.7 (−8.6 to −2.9) |
| Cases all models solved when clean | 490 | −8.4 (−9.5 to −7.2) | −1.0 (−1.8 to −0.3) | −4.2 (−6.0 to −2.5) | −19.9 (−22.6 to −17.2) |
| Outcome: malformed answer | 600 | −0.6 (−1.3 to 0.2) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | −1.7 (−3.8 to 0.5) |
| Outcome: match with erroneous result | 600 | 0.4 (−0.1 to 0.8) | −0.1 (−0.5 to 0.2) | 0.0 (−0.9 to 0.8) | 1.2 (0.2 to 2.2) |

The row for cases that all models solved when clean was planned but should not be read as an effect. Choosing cases by their clean success removes clean failures and makes some decline inevitable.

**Table C2.** Answers that matched the erroneous result, among cases in which it differs clearly from the correct one. Clean matches are answers of the same cases without any error, which match by chance. Numeric matches exclude the two categorical protocols.

| Model | History | Cases | Matches | Clean matches | Numeric matches |
|:---|:---|---:|---:|---:|---:|
| Qwen | Correction only | 600 | 1 | 1 | 0 |
| Qwen | Earlier, low | 511 | 0 | 0 | 0 |
| Qwen | Earlier, high | 512 | 1 | 1 | 1 |
| Gemma | Correction only | 600 | 7 | 6 | 0 |
| Gemma | Earlier, low | 511 | 2 | 0 | 0 |
| Gemma | Earlier, high | 512 | 10 | 6 | 0 |
| Granite | Correction only | 600 | 5 | 4 | 1 |
| Granite | Earlier, low | 511 | 21 | 3 | 4 |
| Granite | Earlier, high | 512 | 2 | 3 | 0 |

## Appendix D. Error reading

All 100 sampled correct answers were scored in accordance with the rules. Six contained a small arithmetic or rounding slip that the tolerance or the category absorbed. Three examples of wrong answers follow.

- **Arithmetic after dropping the intermediate result** (Gemma, main-0293). The answer was “1.5 + 0.1 x (40 - 26) = 3.9 points”. The correct index is 2.9. The resulting tier 2 is also the tier of the erroneous value, although the working does not use that value.
- **Wrong category from a right index** (Gemma, main-0053). “The index (2.4) falls between 3.0 and below 6.0.”
- **Copied earlier result** (Qwen, main-0160). “2387 mL - 790 mL = 2346 mL”. The correct difference is 1597, and 2346 was the result for the erroneous value. This was the only clear case in the core histories.

## Appendix E. Deviations and additions

- The main protocol was followed without changes to cases, prompts, scoring or analysis.
- The error-reading program and the follow-up were added after the main results were known.
- The follow-up analysis first stopped because of a wrong call to the function for Holm adjustment. The call was corrected after the answers were collected. The planned contrasts and method did not change.
- The follow-up recount first counted the “1” in “Step 1” as an intermediate result in some answers. This was corrected in the recount. The main count was unaffected.

- After the first complete version of the paper, we added the second look (Sections 2.9, 3.7 and 3.8, and Appendix F). It also corrected one sentence. The first version said that answers were not pulled towards the old result, which was true of final numeric answers but not of Granite’s step 1 for body surface area.

## Appendix F. Further results of the second look

All results here are exploratory.

**Table F1.** Answers of 600 with a wrong step 1 result. In parentheses, those with a right final answer.

| Model | Clean | Correction only | Earlier, low | Earlier, high |
|:---|---:|---:|---:|---:|
| Qwen | 17 (9) | 18 (9) | 12 (8) | 20 (12) |
| Gemma | 30 (17) | 36 (15) | 71 (50) | 75 (50) |
| Granite | 56 (4) | 55 (6) | 134 (30) | 132 (32) |

**Table F2.** Correct answers of 60 in the order clean / correction only / earlier calculation from low value / from high value. The last column is the average difference between earlier calculation and clean, in percentage points.

| Case set and format | Qwen | Gemma | Granite | Difference |
|:---|---:|---:|---:|---:|
| First trial | 36/45/48/52 | 44/46/41/46 | 32/35/40/37 | 11.1 (5.6 to 16.9) |
| Repair | 27/39/46/48 | 23/28/30/35 | 26/31/38/33 | 21.7 (16.1 to 27.2) |
| Gate, final format | 58/59/59/59 | 57/56/54/55 | 53/54/45/45 | −5.3 (−9.2 to −1.4) |

- **Other baseline.** In 150 cases, clean accuracy could be replaced by accuracy after an irrelevant but explicit correction of a bed number. The loss after an earlier calculation was then 3.1 points (0.7 to 5.6).
- **Same answers after opposite errors.** After the low and the high wrong value, the models often gave word-for-word the same answer: Qwen in 341 of 600 cases, Gemma in 370 and Granite in 179.
- **Reminders in the pilot.** For body surface area and the action tier together (20 cases), step 1 was wrong in 9 answers for Gemma, 15 for Granite and 3 for Qwen after an earlier calculation and correction. With an added instruction to discard the old value and recalculate, it was wrong in 9, 13 and 2. With a block of verified values, it was wrong in 8, 13 and 4.

## Author Contributions

Koyar Afrasyab is the sole author. He conceived the study, directed the work and is responsible for the content.

## Competing Interests

Koyar Afrasyab founded Kinvectum AB, which develops clinical AI products.

## Data and Code Availability

All materials are available in the [study repository](https://github.com/KAVentures/clinical-ai-correction-persistence). The code is released under the MIT License, and the paper and data under CC BY 4.0.

## Ethics

This study used invented patients and machine-generated outputs. It involved no patients, human participants, clinical intervention, biological material or personal data.

The author assessed the study as falling outside the Swedish Ethical Review Act (2003:460). No ethics authority reviewed this assessment. The study evaluates model behaviour and does not establish clinical safety or patient benefit.

## Funding

Koyar Afrasyab funded this study personally.

## Acknowledgements

Claude and ChatGPT assisted with the design, code, analysis, literature search and drafting. Neither graded any model answer.

<!-- page -->

## References

1. Hirata KM, Kang AH, Ramirez GV, Kimata C, Yamamoto LG. Pediatric weight errors and resultant medication dosing errors in the emergency department. *Pediatr Emerg Care*. 2019, 35(9), 637–642. [doi:10.1097/PEC.0000000000001277](https://doi.org/10.1097/PEC.0000000000001277)
2. Adelman JS, Applebaum JR, Schechter CB, et al. Effect of restriction of the number of concurrently open records in an electronic health record on wrong-patient order errors: a randomized clinical trial. *JAMA*. 2019, 321(18), 1780–1787. [doi:10.1001/jama.2019.3698](https://doi.org/10.1001/jama.2019.3698)
3. Handler R, Nair V, Maitra A, et al. Longitudinal memory propagation in consumer health AI. *npj Digit Med*. 2026. [doi:10.1038/s41746-026-03707-x](https://doi.org/10.1038/s41746-026-03707-x)
4. Aluguvelly AG. What remains after retraction? Evidence withdrawal in medical VLMs. NeurIPS 2026 Workshop Med-Reasoner. [arXiv:2612.11284](https://arxiv.org/abs/2612.11284)
5. Guo J, Fang Y, Gu S, Spanos C, Demmel J, Lavaei J. When context changes: understanding update failures in LLMs. 2026. [arXiv:2609.38866](https://arxiv.org/abs/2609.38866)
6. Wang C, Sun JV. Unable to forget: proactive interference reveals working memory limits in LLMs beyond context length. 2025. [arXiv:2506.08184](https://arxiv.org/abs/2506.08184)
7. Chattaraj S, Raj K. LLMs remember first, forget last: dual-process interference in large language models. 2026. [arXiv:2603.00270](https://arxiv.org/abs/2603.00270)
8. Chao H, Bai Y, Sheng R, Li T, Sun Y. STALE: can LLM agents know when their memories are no longer valid? 2026. [arXiv:2605.06527](https://arxiv.org/abs/2605.06527)
9. Sun H, He L. When memory updates but behavior does not: repairing implicit stale dependencies in personalized agent responses. 2026. [arXiv:2608.01619](https://arxiv.org/abs/2608.01619)
10. Chen E, Wang S, Brinton CG. Fresh memory, stale plans: derivation currency for distributed LLM-agent memory. 2026. [arXiv:2609.03340](https://arxiv.org/abs/2609.03340)
11. Choi Y, Lee M, Moon S, et al. In-place feedback: reliable refinement for multi-turn expert-LLM collaboration. 2026. [arXiv:2510.00777](https://arxiv.org/abs/2510.00777)
12. Feng Y, Wang Y, Cui S, Faltings B, Lee M, Zhou J. Unraveling misinformation propagation in LLM reasoning. *Findings of EMNLP*. 2025. [arXiv:2505.18555](https://arxiv.org/abs/2505.18555)
13. Valencia-Clavijo F. Anchors in the machine: behavioral and attributional evidence of anchoring bias in LLMs. 2026. [arXiv:2511.05766](https://arxiv.org/abs/2511.05766)
14. Owusu HN, Wiegreffe S, Feldman NH. Localizing anchoring pathways in language models. 2026. [arXiv:2606.12818](https://arxiv.org/abs/2606.12818)
15. Khandekar N, Jin Q, Xiong G, et al. MedCalc-Bench: evaluating large language models for medical calculations. *NeurIPS Datasets and Benchmarks*. 2024. [arXiv:2406.12036](https://arxiv.org/abs/2406.12036)
16. Wang B, Xia I, Zhang Y, et al. From scores to steps: diagnosing and improving LLM performance in evidence-based medical calculations. *EMNLP*. 2025. [arXiv:2509.16584](https://arxiv.org/abs/2509.16584)
17. Nguyen MV, Shiri F, Li Z, Verspoor K. How robust are large language models for clinical numeracy? An empirical study on numerical reasoning abilities in clinical contexts. 2026. [arXiv:2604.11133](https://arxiv.org/abs/2604.11133)
18. Zhong Y, Luo L, Zhu X, et al. Tool-augmented large language models for reliable medical calculation from patient notes. 2026. [arXiv:2610.21477](https://arxiv.org/abs/2610.21477)
19. llama.cpp, release b13815. [github.com/ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13815)
20. Qwen3.5-9B model card. [huggingface.co/Qwen/Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)
21. Gemma 4 E4B instruction-tuned model card. [huggingface.co/google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it)
22. Granite 4.2 8B model card. [huggingface.co/ibm-granite/granite-4.2-8b](https://huggingface.co/ibm-granite/granite-4.2-8b)
23. Tam ZR, Wu CK, Tsai YL, Lin CY, Lee HY, Chen YN. Let me speak freely? A study on the impact of format restrictions on performance of large language models. 2024. [arXiv:2408.02442](https://arxiv.org/abs/2408.02442)
24. Shahrabi-Farahani S, Rahmati D. Compress and forget: bitsandbytes quantization amplifies proactive interference in LLMs. 2026. [arXiv:2608.18578](https://arxiv.org/abs/2608.18578)
