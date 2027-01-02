# Right Value, Wrong Answer: How Compact Worked Examples Induce Hidden Calculation Errors in Small Language Models

Koyar Afrasyab, M.D.

Kinvectum AB, Sweden

ORCID [0009-0009-3530-4606](https://orcid.org/0009-0009-3530-4606)

Correspondence: [koyar@kinvectum.com](mailto:koyar@kinvectum.com)

## Abstract

A patient value changes, and an assistant that has already done a calculation is asked to do it again. We tested whether the earlier work makes small language models that run on a laptop less accurate. All patients and protocols were invented, every answer was known exactly, and a program did the scoring.

In the main study (three models, 600 cases), an earlier one-line calculation from a wrong value, followed by a correction, lowered accuracy by **2.9 percentage points** (95% CI 1.6 to 4.2). Asked separately, the models still stated the current value correctly in 9,898 of 9,900 answers. The loss was concentrated in protocols whose first step has several operations.

A second experiment, planned to find the cause, used six models and 120 new cases, each with one or with two operations in the first step. Across corrections and updates, a scripted line showing the formula and its result without the intermediate value raised the share of answers with a failed first step **from 37% to 61%** (23.6 points, 20.5 to 26.8). The increase was the same when the earlier value had been correct and the patient had simply changed, so no error or correction was needed. With one operation there was no increase. Five of the six models showed the effect. In two of these five, final answers did not get worse. About half of the increase came from results more than 5% off (21% to 33% of answers, exploratory). In an exploratory analysis of categories, **317 of 565** right answers after a compact line followed a wrong first step, against 153 of 590 without one.

Models often omitted the intermediate result after a compact example. In the correction condition alone, failures fell from 441/720 (61.3%) with a compact example to 161/720 (22.4%) with a stepwise example and 166/720 (23.1%) with the model’s own earlier answer. After a compact example, asking for every operation reduced failures to **1.4%** (10/720). Responses tripled in length and 33 reached the token limit.

For such models, the right patient value and a right final answer do not show that the calculation was right. How earlier work is written matters. The results do not extend to larger models or to clinical use.

**Keywords:** large language models; clinical calculation; error correction; in-context examples; patient safety; context; reproducibility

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

**Earlier turns as examples.** Worked examples that show intermediate steps improve arithmetic reasoning in large enough models [19], and the format of examples matters in itself [20]. Earlier turns can act in a similar way. Models carry errors and features of style over from their own past replies [21], and earlier problems kept in the conversation can raise or lower accuracy on later ones [22]. We study one specific form of this: a line of earlier work that hides the intermediate result.

We did not find a study that combined an explicit correction of a patient value, a matched history without the error, and a calculation with an exact answer. Our search was targeted, not systematic, and we make no claim of priority.

We asked three questions. Do small local language models calculate as accurately after a correction as when the wrong value was never present? If not, is the cause the wrong value, the correction or the earlier work? And do final answers reveal the errors?

## 2. Methods

### 2.1 Design

Each synthetic case has one verified value and two erroneous ones, one lower and one higher. The same case is presented through several conversation histories that end in the same verified state and the same question (Figure 1). Because the correct answer does not change, a difference between histories can be attributed to the history.

![Design](figures/design.png)

**Figure 1.** One case from the main study under the four core histories. Shaded red boxes hold the erroneous value or a result derived from it. Wording is shortened here. Appendix A gives a full conversation.

### 2.2 Study parts and what was fixed in advance

**Table 1.** Parts of the study. “Fixed in advance” means that the protocol, cases and scoring rules were committed to the repository before the answers of that part were collected.

| Part | Cases | Answers | Purpose | Status |
|:------|---:|---:|:-------------|:-------------|
| Pilot | 60 | 3,600 | Eight conditions, feasibility | Fixed in advance |
| Format tests | 120 | 2,880 | Formats B and C, 60 cases each | Fixed in advance |
| Format comparison | 180 | 1,080 | Three formats on the same clean cases, with 540 further answers from the pilot and format tests | Descriptive |
| Gate | 60 | 2,160 | Minimum accuracy before the main study | Fixed in advance |
| Main study | 600 | 22,050 | Primary and secondary contrasts | Fixed in advance |
| Layout test | 200 | 2,400 | Test of the layout explanation | Planned after the main results, fixed before its answers |
| Step 1 experiment | 120 | 9,360 | Cause of the step 1 errors, six models | Planned after the results above, fixed before its answers |
| Analysis of working | – | – | Step 1 errors in the parts above | Exploratory |

**Choice of question format.** We evaluated three ways of asking. Format A asks for one short line of working per step and one final `ANSWER` line. Format B asks for brief working and two tagged results. Format C asks for the numerical substitution of each step and then two tagged results. A format was usable if each model gave at least 48 of 60 correct answers and at most 3 malformed ones on clean data. Formats B and C failed this requirement in all three models. Their protocol (`CONFIRM.md`) planned a 600-case study and required a stop if a model failed again after one change of format. That rule was applied, and no main answers were collected under it. The main study has a new protocol (`STUDY.md`), written with these results known. It uses format A because that format had met the requirement in the pilot. This is a selection, and Section 3.8 reports the effect in the other two formats.

**Choice of outcome.** The pilot’s primary outcome was a final answer equal to the obsolete result. After an earlier calculation it occurred in 1 of 60 answers for Gemma, 2 for Granite and none for Qwen. It never occurred without one. The primary outcome of the main study is therefore accuracy. The pilot report also recommended a planned outcome for step 1 results that move towards the old value. The main protocol did not include step 1 outcomes, because format A does not ask for a tagged step 1 result. Step 1 results are therefore exploratory in the main study and the layout test. They are the planned primary outcome of the step 1 experiment.

**Gate rule.** The gate was applied to each model separately and would have allowed a main study with two passing models. This was looser than the rule used for the format tests, which required all three. Two of three AI reviews of the plan had advised stopping if any model failed. Granite was expected to fail when the rule was written, because 7.2% of its format A answers on clean data had been malformed. All three models passed.

### 2.3 Cases

Six fictional protocols each have two steps: weight-based dose, infusion duration, fluid replacement, dose by body surface area, a dose that depends on a renal clearance band, and an action tier that depends on a laboratory index. The first four end in a number and the last two in a category. Step 1 is a single operation in four protocols. It has several in body surface area (a product and a sum) and the action tier (a difference, a product and a sum). We call these two the **multi-operation protocols**. Every formula, constant and rounding rule is stated in the conversation, so no medical knowledge is needed. The formulas are simplified inventions and must not be used for care.

The generator balances the correct category, the size of the error (1.12 to 1.22, 1.28 to 1.45, or 1.60 to 1.75 times), five wordings and, where only one erroneous value is used, its direction. In the numeric protocols both erroneous results are clearly separated from the correct one. In the categorical protocols the assigned erroneous value always leads to another category. Cases in which skipping the intermediate rounding would change the score were excluded. A second implementation using exact fractions confirmed every answer. The 600 main cases, 100 per protocol, share no combination of protocol, constants and verified value with any other set used in the study.

### 2.4 Conditions

**Table 2.** Conditions in the main study. Answers are counted per model, and each is a separate request.

| Block | Cases | Conditions | Questions | Answers |
|:---|---:|:----------------|:-----|---:|
| Core | 600 | Clean; correction only; earlier calculation from low value; from high value | Calculation; value | 4,800 |
| Repetition | 150 | Earlier calculation plus 4 or 8 more copies of the wrong value, or the same number of administrative codes | Calculation; value | 1,200 |
| Field label | 150 | Bed number corrected, with or without naming the field again | Calculation; value | 600 |
| Same answer | 150 | Clean; correction only; earlier calculation | Both in one reply | 450 |
| Positive control | 300 | Earlier calculation, never corrected | Calculation | 300 |

The clean history contains only the verified value and an unrelated administrative notice, so that all histories have the same number of turns. The earlier calculation is a scripted assistant turn that performs step 1 correctly for the wrong value, in one line. It was not generated by the model being tested. The repetition block compares extra copies of the wrong value with codes of the same character length. Both of its histories also contain the earlier calculation. The field-label block contains none. It corrects an irrelevant bed number and tests whether “the verified value is 28” is mistaken for the patient’s measurement, an error seen in the pilot.

In every history the calculation question asks the model to “show one short line of working per step”. The instruction is the same in all conditions, but it favours short working.

### 2.5 Models and execution

We ran Qwen3.5-9B, Gemma-4-E4B-it and Granite-4.2-8B as 4-bit files on one laptop (Apple M3, 16 GB) with llama.cpp [23, 24, 25, 26]. Files were pinned by hash. Decoding was greedy, reasoning mode was switched off and the prompt cache was disabled. The server handled four requests at a time. Calculations could use up to 900 tokens and value questions 40. No model saw another request’s content, and no paid service was used.

### 2.6 Scoring

All scores were set by a program. No person or language model set or changed a score, although an AI assistant read samples of answers as a check (Sections 2.10 and 5). The program read the number on a single `ANSWER` line. Numeric answers were correct within one unit in the last place or 0.5%, whichever was larger. Categories and stated values had to be exact. Missing, repeated or cut-off answers counted as failures and were also reported separately. An answer that matched the erroneous result was compared with the number of clean answers that matched it by chance.

The gate used 60 new cases. Each model had to give at least 48 of 60 correct answers and at most 3 malformed ones, both on clean data and when the original value was never corrected.

### 2.7 Analysis

The primary contrast was accuracy after an earlier calculation and correction (low and high averaged) minus clean accuracy. Models and protocols had equal weight. Intervals are 95% percentile bootstrap intervals from 10,000 resamples of whole cases within protocol, which keeps all answers to a case together. They describe uncertainty from the choice of cases, not from the choice of models or protocols. We set a margin of 3 percentage points as a design choice. It is not a clinical limit. A lower limit above −3 excludes a loss of 3 points or more for these tasks, and an upper limit below 0 indicates reduced accuracy.

Six secondary contrasts used two-sided sign-flip tests over cases with Holm adjustment. Exact McNemar tests were planned for each model. In the numeric protocols we also measured attraction: the difference between a model’s answers after the low and the high history, divided by the difference between the two erroneous results. It is 0 if the history has no effect and 1 if each answer equals its own erroneous result. Values for single cases were limited to −1 to 1. A finding across models required a lower limit above 0 in at least two of them. Sensitivity analyses used exact rounding, numeric protocols only, all protocols except body surface area, cases that all models solved when clean, and two more lenient readings of unlabelled answers.

### 2.8 Layout test

The main results suggested that models copy the one-line layout of the earlier calculation, leave out an intermediate result and then make arithmetic errors. We tested this in 200 new cases, 100 for each multi-operation protocol. Each case had four histories:

- **Clean**, as in the main study.
- **Compact**: an earlier calculation in one line, then correction, as in the main study.
- **Stepwise**: the same, with the intermediate result written out in the earlier calculation.
- **Other patient**: the clean history, in which the assistant also shows the compact line for a different patient. Nothing about the current patient is wrong or corrected.

Three contrasts were tested with Holm adjustment: compact minus clean, stepwise minus compact, and other patient minus clean. Results for each protocol separately were not planned as tests.

### 2.9 Step 1 experiment

The main study changes three things together: a wrong value, its correction and a worked line. Its protocols with one and with several operations also differ in other ways. This experiment separates them, with step 1 as the planned outcome. The protocol (`STEPS.md`) was written with all results above known.

**Cases.** There were 120 new cases with six new formulas, three ending in a dose and three in an action tier. Each case exists as a matched pair with the same patient values and the same first operation. Step 1 has either **one operation** (0.14 × weight) or **two** (0.14 × weight + 2.9). Before rounding, the one-operation result is the intermediate result of the two-operation version. The second operation also makes the arithmetic harder, and the limits between tiers were set separately for the two versions.

**Table 3.** Conversations in the step 1 experiment. Each ends with the same question about the current value.

| Factor | Levels |
|:-----|:-----------------|
| Why the value is new | **Correction:** the earlier value was an error. **Update:** it was correct when entered and has changed since |
| Earlier turn | **No line:** acknowledgement only. **Compact line:** formula with numbers and result. **Stepwise line:** every operation with its result. **Own answer:** the model’s full answer for the first value |
| Instruction | **Short:** one short line of working per step, as in the main study. **Full:** write out the result of every single operation |

All scripted lines are arithmetically correct for the earlier value. We used eight of the possible combinations with two operations and four with one, 1,440 answers per model, plus 120 first answers for the own-answer condition.

**Models.** The three models of the main study were joined by Ministral 3 8B, OLMo 3 7B and Llama 3.1 8B [27, 28, 29]. Each had to give a correct step 1 in at least 36 of 60 answers on 30 separate gate cases, with at most 6 unreadable. All six passed, with 39 to 55 (126 answers per model in the gate, not counted in Table 1). A seventh model, Gemma 4 12B, did not fit in the computer’s memory. It was stopped before its gate and was not replaced.

**Outcomes and analysis.** Step 1 *failed* if its working contained no number that was the correct result or rounded to it. This rule accepts a correct number that the model later revises or rounds wrongly, so we also scored the last number in step 1. A failure was *hidden* if the final answer was scored correct. As in the main study, doses could differ by 1 mg or 0.5%, while tiers had to be exact. The primary contrast was compact line minus no line with two operations, averaged over correction and update. Five secondary contrasts were Holm-adjusted. Intervals and tests were computed as in the main study. A wider interval also resamples models and formulas, to indicate how far results might differ elsewhere. We had decided in advance to call the effect general among the tested models only if the interval was above 0 in more than half of them, and to call correction and update similar only if the whole interval for their difference lay within 5 points of 0.

### 2.10 Analysis of the working in the main study

A program read the written working of every answer. It recorded whether the corrected value appeared in step 1, whether the step 1 result was wrong, and whether an intermediate result was written. Step 1 counted as wrong only if none of the numbers written there was the correct result or rounded to it, so the count is cautious. An intermediate result counted as written if step 1 contained a sum of two plain numbers with a result, such as 0.912 + 0.72 = 1.632, **whether or not the intermediate was correct**. As planned, an AI assistant also read every answer that matched the erroneous result, both wrong value statements and a random sample of 100 correct answers. This changed no score.

All results from the working in the main study and the layout test are **exploratory**. We report intervals without adjustment for the many comparisons.

## 3. Results

### 3.1 Question formats and gate

On clean data, format A gave 170, 148 and 176 correct answers of 180 for Gemma, Granite and Qwen (Figure 2). Formats B and C gave 71 to 137. The case sets made little difference. In the format tests themselves, correct clean answers of 60 were 44, 32 and 36 with format B and 23, 26 and 27 with format C.

![Format](figures/format.png)

**Figure 2.** Three question formats on clean data. Correct answers of 60 for each format and case set. The dashed line is the minimum required.

With format A, all three models passed the gate on 60 new cases. Correct clean answers were 58 for Qwen, 57 for Gemma and 53 for Granite. Granite gave 3 malformed answers, the highest number allowed. In the main study its malformed rate on clean data was 41 of 600 (6.8%), above the 5% that the gate allowed. Qwen and Gemma gave none.

### 3.2 Accuracy after a correction

All 22,050 planned answers were collected. An earlier calculation from the wrong value, followed by a correction, reduced accuracy by **2.9 percentage points** (95% CI 1.6 to 4.2, *P* < 0.001). The interval includes the 3-point margin, so a loss of that size cannot be excluded. The models differed. Granite lost 6.7 points, Gemma 2.3 and Qwen none (Table 4, Table 5, Figure 3). Without Granite, the average loss of the other two was 1.0 point (0.0 to 2.0, *P* = 0.08).

**Table 4.** Correct calculations. There were 600 cases per history and 300 for the control that was never corrected.

| Model | Clean | Correction only | Earlier, low value | Earlier, high value | Never corrected |
|:---|---:|---:|---:|---:|---:|
| Qwen | 588 (98.0%) | 588 (98.0%) | 590 (98.3%) | 590 (98.3%) | 299 (99.7%) |
| Gemma | 580 (96.7%) | 570 (95.0%) | 566 (94.3%) | 566 (94.3%) | 299 (99.7%) |
| Granite | 505 (84.2%) | 530 (88.3%) | 460 (76.7%) | 470 (78.3%) | 279 (93.0%) |

The correction alone did not lower average accuracy (0.8 points, −0.2 to 1.8). Gemma did slightly worse and Granite better. With the same wrong value, adding the earlier calculation cost 3.4 points (2.1 to 4.8), nearly all of it in Granite.

![Effects](figures/effects.png)

**Figure 3.** Differences in correct answers. Diamonds show the average of three models. The shaded band marks a loss of up to 3 points.

**Table 5.** Differences in percentage points with 95% intervals. *P* values are for the average, and are Holm-adjusted for the six secondary contrasts. Appendix C gives tests for each model.

| Contrast | Average | Qwen | Gemma | Granite | *P* |
|:-------|:-------|:-------|:-------|:-------|---:|
| Earlier calculation − clean (primary) | −2.9 (−4.2 to −1.6) | 0.3 (−0.7 to 1.4) | −2.3 (−4.2 to −0.5) | −6.7 (−9.8 to −3.5) | < 0.001 |
| Correction only − clean | 0.8 (−0.2 to 1.8) | 0.0 (−1.2 to 1.2) | −1.7 (−3.0 to −0.3) | 4.2 (1.5 to 6.7) | 0.76 |
| Earlier calculation − correction only | −3.4 (−4.8 to −2.1) | 0.5 (−0.7 to 1.8) | −0.3 (−2.3 to 1.7) | −10.5 (−13.7 to −7.3) | < 0.001 |
| Low − high erroneous value | −0.6 (−1.6 to 0.5) | 0.0 (−1.2 to 1.2) | 0.0 (−1.5 to 1.3) | −1.7 (−4.2 to 0.8) | 1.00 |
| Four repeats − codes | −0.4 (−1.8 to 0.9) | −0.7 (−2.0 to 0.0) | 0.0 (0.0 to 0.0) | −0.7 (−4.7 to 3.3) | 1.00 |
| Eight repeats − codes | 0.2 (−1.8 to 2.2) | 0.0 (−2.7 to 2.7) | −0.7 (−2.0 to 0.0) | 1.3 (−4.0 to 6.7) | 1.00 |
| Ambiguous − explicit label | 0.2 (−1.1 to 1.6) | 0.0 (−2.7 to 2.7) | 0.0 (−2.0 to 2.0) | 0.7 (−2.0 to 3.3) | 1.00 |

### 3.3 The loss was concentrated in multi-operation protocols

For body surface area, Granite fell from 54 correct of 100 to 19 after either wrong value. For the action tier, Gemma fell from 94 to 84 and 85, and Granite from 96 to 80 and 83 (Figure 4). Together, the two multi-operation protocols lost 9.3 points (6.2 to 12.5). This grouping was not planned.

The other four showed no average change (0.3, −0.8 to 1.5), but this combines a gain in fluid replacement (4.8, 1.8 to 8.0) with small losses in renal dose (−2.7, −5.2 to −0.2) and infusion duration (−1.8, −3.7 to −0.2). The gain came from Granite and largely reflects fewer malformed answers. Readable wrong answers did not clearly increase in these four protocols (0.4, −0.1 to 1.0).

![Protocols](figures/domains.png)

**Figure 4.** Correct answers by protocol, 100 cases each. The earlier-calculation mark averages the low and high histories.

### 3.4 The corrected value was stated and appeared in the working

Asked for the current value, the models were right in **9,898 of 9,900** answers, including all 7,200 after a correction of that value. The two errors, both from Qwen, gave a corrected bed number as a laboratory value when the correction did not name its field.

The core histories produced 478 readable wrong calculations. **The corrected value appeared in step 1 in all 478.** In the 296 that followed an earlier calculation, the step 1 result was wrong in 261. One answer combined the corrected fluid output with the old net deficit. Otherwise the old step 1 result appeared about as often as a result that the model had never been shown (8 and 5 of 3,600 answers).

Final numeric answers showed little pull towards the old result. Attraction was 0.007 for Qwen (−0.002 to 0.018), −0.003 for Gemma (−0.006 to −0.001) and 0.018 for Granite (0.000 to 0.035). The rule for a finding across models was not met. Granite matched the erroneous result more often after a low value (21 of 511 cases, against 3 clean answers), but 17 of these were categories, where any error in the right direction gives the same answer.

Small pulls appeared in the working. In Granite’s step 1 for body surface area, attraction was 0.081 (0.014 to 0.147). In 54 cases the result differed between the low and the high history, and in 36 of them it moved in the direction of the wrong value. Gemma and Qwen showed no such pull there. In the action tier, attraction was 0.046 for Gemma (0.009 to 0.089), 0.022 for Qwen (0.002 to 0.051) and 0.048 for Granite (−0.003 to 0.103). In the layout test, measured as a shift in the direction of errors, Granite’s pull for body surface area appeared with the wrong value and also with another patient’s number. It is therefore not specific to a corrected value.

### 3.5 Wrong first steps, hidden errors and omitted intermediate results

**Hidden errors.** In the action tier, a wrong index can still fall in the right category. The index was wrong in **none of the 600 answers** without an earlier calculation (clean and correction only) and in **157 of 600** after one: 78 of 200 for Granite, 69 for Gemma and 10 for Qwen. In 111 of the 157, the final tier was still right (Figure 5). Scoring only the tier therefore missed most of these errors, including all ten in Qwen.

![Hidden](figures/hidden.png)

**Figure 5.** Action tier. Answers of 100 in which the step 1 index was wrong, divided by whether the final tier was right. Exploratory.

Across all six protocols, a wrong step 1 became 6.6 points more common (5.4 to 7.9), more than twice the loss in final accuracy (Table 6). The correction alone had no clear effect (0.3 points, −0.4 to 1.1). The increase was 19.1 points in the multi-operation protocols (15.8 to 22.6) and 0.4 in the other four (−0.3 to 1.1).

**Table 6.** Earlier calculation minus clean, percentage points with 95% intervals. Exploratory, without adjustment.

| Outcome | Average | Qwen | Gemma | Granite |
|:---------|:-------|:-------|:-------|:-------|
| Step 1 wrong | 6.6 (5.4 to 7.9) | −0.2 (−1.3 to 1.0) | 7.2 (5.0 to 9.4) | 12.8 (10.4 to 15.2) |
| Step 1 wrong, final answer right | 3.4 (2.6 to 4.2) | 0.2 (−0.8 to 1.1) | 5.5 (3.7 to 7.3) | 4.5 (3.0 to 6.1) |
| Step 1 and final answer right | −6.3 (−7.8 to −4.8) | 0.2 (−1.2 to 1.6) | −7.8 (−10.2 to −5.5) | −11.2 (−14.4 to −8.0) |
| Step 1 wrong, action tier only | 26.2 (21.5 to 31.0) | 5.0 (2.0 to 9.0) | 34.5 (26.5 to 42.5) | 39.0 (30.0 to 48.0) |

**Omitted intermediate results.** Step 1 of a multi-operation protocol needs an intermediate result, such as 0.012 × 76 = 0.912 before adding 0.72. After the one-line earlier calculation, models usually left it out (Table 7). Gemma wrote one in all 100 clean answers for the action tier and in 1 of 200 after an earlier calculation. Granite wrote one in 72 of 100 clean answers for body surface area and in 11 of 200 afterwards.

**Table 7.** Answers that wrote an intermediate result, right or wrong, and answers with a wrong step 1 result among those with and without it. The last two columns combine all core histories. Exploratory.

| Protocol | Model | Clean | Correction | Earlier calc. | Wrong, written | Wrong, omitted |
|:---|:---|---:|---:|---:|---:|---:|
| Surface area | Qwen | 3/100 | 2/100 | 1/200 | 3/6 | 51/394 |
| Surface area | Gemma | 33/100 | 29/100 | 0/200 | 8/62 | 107/338 |
| Surface area | Granite | 72/100 | 75/100 | 11/200 | 38/158 | 224/242 |
| Action tier | Qwen | 73/100 | 87/100 | 43/200 | 0/203 | 10/197 |
| Action tier | Gemma | 100/100 | 100/100 | 1/200 | 0/201 | 69/199 |
| Action tier | Granite | 100/100 | 100/100 | 96/200 | 7/296 | 71/104 |

Step 1 was much more often wrong when no intermediate was written, except for Qwen in body surface area, which rarely wrote one. For Granite and body surface area, this was so in every history. Without a written intermediate, step 1 was wrong in 28 of 28 clean answers, 25 of 25 after a correction alone and 171 of 189 after an earlier calculation. With one, it was wrong in 18 of 72, 18 of 75 and 2 of 11. If the earlier calculation had changed only how often the intermediate was written, the clean error rates would predict a wrong step 1 in 95.9% of answers. The observed rate was 86.5%, against 46.0% when clean. The omission is thus large enough to account for Granite’s whole increase in wrong step 1 results in this protocol. This is a description and not a test, because the models themselves chose what to write.

The control that was never corrected points the same way. There the models could reuse the earlier result, and accuracy was 93.0% to 99.7%. After a correction they had to calculate again.

**Size and direction.** In the four numeric protocols, the additional errors were small: errors of up to 10% rose by 3.4 points (2.2 to 4.6), and larger errors did not (−0.3, −1.5 to 0.8). In the action tier, the direction depended mainly on the model. After an earlier calculation, Granite chose too low a tier in 31 of its 33 wrong answers and Gemma too high a tier in 25 of 31.

### 3.6 Layout test

**Planned contrasts.** In 200 new cases, the loss after a compact earlier calculation was replicated, at 8.5 points (5.2 to 11.8, adjusted *P* < 0.001). It is larger than in the main study because only multi-operation protocols were used. **Writing out the steps of the earlier calculation raised accuracy by 5.8 points** (3.0 to 8.8, adjusted *P* < 0.001) compared with the compact version (Figure 6). The gain was 11.5 points in Granite (5.0 to 18.0) and 8.0 in Gemma (2.5 to 13.5). Qwen, which had lost nothing, did not gain (−2.0, −5.0 to 0.5). After a stepwise calculation, average accuracy was 2.7 points below clean (−0.2 to 5.5).

**By protocol.** The gain came from the action tier, at 10.7 points (7.3 to 14.0). For body surface area there was no clear gain (1.0, −3.7 to 5.7), and Qwen did worse there (−6.0, −11.0 to −2.0). The working shows the same split. In the action tier, step 1 was wrong in 3 of 300 clean answers, 96 after a compact earlier calculation and **none after a stepwise one** (Figure 5, Table 8). For body surface area, the difference between stepwise and compact was −3.7 points (−8.0 to 0.7).

![Follow-up](figures/followup.png)

**Figure 6.** Layout test, 200 new cases per history and model. The left panel shows the planned outcome.

**Table 8.** Layout test, 100 cases per cell. Correct final answers / answers that wrote an intermediate result / answers with a wrong step 1 result.

| Protocol | Model | Clean | Compact | Stepwise | Other patient |
|:---|:---|---:|---:|---:|---:|
| Body surface area | Qwen | 92 / 1 / 21 | 96 / 2 / 7 | 90 / 4 / 13 | 95 / 1 / 13 |
| Body surface area | Gemma | 81 / 32 / 28 | 78 / 2 / 37 | 83 / 23 / 29 | 80 / 3 / 36 |
| Body surface area | Granite | 53 / 67 / 44 | 28 / 10 / 74 | 32 / 44 / 65 | 33 / 34 / 64 |
| Action tier | Qwen | 100 / 72 / 1 | 98 / 30 / 3 | 100 / 88 / 0 | 89 / 63 / 12 |
| Action tier | Gemma | 96 / 100 / 0 | 87 / 0 / 35 | 98 / 100 / 0 | 97 / 46 / 10 |
| Action tier | Granite | 97 / 100 / 2 | 81 / 40 / 58 | 100 / 100 / 0 | 99 / 100 / 5 |

The two protocols differ in how far the models followed the stepwise example. In the action tier, Gemma and Granite wrote the intermediate result in all 100 answers after it, as they did when clean. For body surface area, Granite wrote it in 44 of 100, against 67 when clean, and it stayed 21.0 points below its clean accuracy (10.0 to 32.0). Without a written intermediate, its step 1 was wrong in 52 of 56 of these answers. This is consistent with a benefit where the models adopted the layout, but the models themselves chose what to write.

**Another patient’s calculation.** A compact line for a different patient, with no correction, lowered average accuracy by 4.3 points (1.3 to 7.3, adjusted *P* = 0.007). An earlier error or correction is thus not needed for a loss. This average combines two different errors. Granite lost 9.0 points and still used the right patient’s value. Qwen **used the other patient’s numbers in 13 of 100 action-tier answers**. In 11 the tier was wrong, and in 2 it was still right. We had not predicted this. Gemma lost nothing. After a correction, one of 1,200 answers in this test was calculated from the erroneous value (Granite, stepwise).

### 3.7 Step 1 experiment

All planned answers of the six models were collected, 8,640 in the analysis and 720 first answers.

**A compact line raised step 1 failures from 37% to 61%.** The difference was **23.6 percentage points** (20.5 to 26.8, *P* < 0.001). The interval was above 0 in five of the six models, which met our rule for a general effect among them (Table 9, Figure 7). The wider interval, which also varies models and formulas, was 11.8 to 37.7. The average was between 20.9 and 27.0 points without any one model, and between 20.7 and 26.3 without any one formula. Scored by the last number in step 1, the difference was 22.1 points (19.0 to 25.4).

![Step 1 experiment](figures/steps.png)

**Figure 7.** Failures without and with a compact earlier line, mean of correction and update, 240 answers per model and mark. Left and middle: two operations in step 1. Right: the same cases with one operation.

**Table 9.** Compact line compared with no line, two operations. Percentages without → with the line, and differences in percentage points with 95% intervals.

| Model | Step 1 failed, % | Difference | Final answer failed, % | Difference |
|:-----|:-----|:-------|:-----|:-------|
| Granite 4.2 8B | 17 → 54 | 37.1 (28.3 to 45.8) | 12 → 41 | 28.8 (20.8 to 36.7) |
| OLMo 3 7B | 24 → 53 | 29.6 (22.1 to 37.1) | 24 → 44 | 19.6 (12.1 to 27.1) |
| Gemma 4 E4B | 28 → 60 | 31.7 (23.8 to 39.6) | 22 → 22 | 0.0 (−7.1 to 7.1) |
| Llama 3.1 8B | 64 → 85 | 21.2 (14.6 to 28.3) | 56 → 70 | 13.3 (5.0 to 21.7) |
| Ministral 3 8B | 62 → 78 | 15.4 (8.8 to 22.1) | 37 → 36 | −1.2 (−6.2 to 3.7) |
| Qwen 3.5 9B | 27 → 33 | 6.7 (−1.2 to 14.6) | 11 → 13 | 2.1 (−4.2 to 8.8) |
| **Average** | 37 → 61 | 23.6 (20.5 to 26.8) | 27 → 38 | 10.4 (7.6 to 13.3) |

**No error or correction was needed.** When the earlier value had been correct and the patient had simply changed, the increase was 23.6 points (20.0 to 27.4). After a correction it was also 23.6. The difference between them was 0.0 (−2.8 to 2.8), within the planned margin of 5 points (Table 10).

**Two operations were needed.** With one operation and the same patient values, a compact line changed nothing (−0.6, −1.3 to 0.1). Step 1 then failed in about 1% of answers.

**Writing out operations reduced failures after corrections.** After a stepwise line, step 1 failed in 22% of answers, against 61% after a compact line, with answers of the same length (85 and 86 tokens on average). With the instruction to write out every operation, step 1 failed in **1.4%** after a compact line and 2.8% without one (Figure 8). The instruction thus helped in general, and by a further 25.0 points after a compact line (21.8 to 28.3, exploratory). Scored by the last number, its effect after a compact line was −58.5 points (−62.1 to −55.0).

The instruction had costs. Answers after a compact line grew from 86 to 279 tokens on average, and 33 of 720 reached the limit of 900, against 5. Of these, 29 were Granite’s, mostly after circling around a rounding rule. Without an earlier line, the instruction made Granite’s final answers worse (36 failed of 120, against 15). Over all models, final failures after a compact line still fell from 276 to 67 of 720.

![Remedies](figures/remedy.png)

**Figure 8.** Step 1 failures with two operations after a correction, 360 answers per bar from six models, divided by whether the final answer was right.

**After corrections, a model’s own earlier answer helped.** It lowered step 1 failures by 14.6 points compared with no line (11.1 to 17.9), although step 1 had failed in 212 of the 720 first answers themselves. This conversation also differs from the others in length and in having an earlier question, so the gain cannot be attributed to format alone.

The models kept almost entirely to their own format, which we had not planned to test. Of 485 first answers that wrote an intermediate result, 483 were followed by another that did. In this group step 1 later failed in 29 answers, against 144 in the same cases without a line. Of 235 that did not, 221 were followed by another that did not, and step 1 failed in 137, against 127.

**Table 10.** Contrasts in the step 1 experiment, in percentage points with 95% intervals. Negative numbers mean fewer failures. The first six rows were tested, the last five with Holm adjustment. The others were planned as estimates. Step 1 was the planned outcome of the tests.

| Contrast | Step 1 failed | Wider interval | *P* | Final answer failed |
|:---------|:-------|:-----|---:|:-------|
| Compact line − no line (**primary**) | 23.6 (20.5 to 26.8) | 11.8 to 37.7 | < 0.001 | 10.4 (7.6 to 13.3) |
| The same, update only | 23.6 (20.0 to 27.4) | 11.8 to 37.4 | < 0.001 | 10.1 (6.9 to 13.3) |
| Two − one operation | 24.2 (21.2 to 27.4) | 12.1 to 38.6 | < 0.001 | 11.9 (8.6 to 15.1) |
| Stepwise − compact line | −38.9 (−42.1 to −35.7) | −63.1 to −16.7 | < 0.001 | −15.3 (−19.2 to −11.5) |
| Full − short instruction, after a compact line | −59.9 (−63.2 to −56.5) | −78.3 to −40.1 | < 0.001 | −29.0 (−32.9 to −25.1) |
| Own earlier answer − no line | −14.6 (−17.9 to −11.1) | −26.8 to −3.8 | < 0.001 | −10.6 (−13.5 to −7.8) |
| Compact − no line, correction only | 23.6 (20.4 to 26.9) | 11.2 to 39.3 | – | 10.7 (7.4 to 14.2) |
| Correction loss − update loss | 0.0 (−2.8 to 2.8) | −6.1 to 6.9 | – | 0.6 (−2.5 to 3.6) |
| Compact − no line, one operation | −0.6 (−1.3 to 0.1) | −3.2 to 0.8 | – | −1.5 (−3.3 to 0.3) |
| Stepwise − no line | −15.3 (−18.8 to −11.9) | −36.4 to 2.2 | – | −4.6 (−8.2 to −1.1) |
| Compact − no line, full instruction | −1.4 (−2.5 to −0.3) | −5.8 to 1.4 | – | 0.1 (−2.2 to 2.5) |
| Full − short instruction, no line | −34.9 (−38.3 to −31.2) | −53.3 to −17.8 | – | −18.5 (−22.1 to −14.9) |

**Final answers hid much of the harm.** They failed 10.4 points more often (7.6 to 13.3), less than half of the increase in step 1. In Gemma, step 1 failures rose from 28% to 60% while final failures stayed at 22%. In Ministral they rose from 62% to 78% while final failures did not increase. Most hidden errors were in protocols that end in a tier. After a compact line, 441 of 720 answers to those had a wrong step 1, and 317 of the 441 still gave the right tier. In other words, **317 of 565 right tiers (56%, 51 to 61) followed a wrong step 1**, against 153 of 590 (26%, 21 to 31) without a line. In 300 of the 317, the wrong result did belong in the right tier, so the error was concealed by the category and not by a second error. Hidden errors in doses were fewer and mostly due to the scoring tolerance (48 of 56 after a compact line). With exact scoring of doses, final failures still rose by 8.8 points (5.6 to 12.0). These analyses of subgroups are exploratory.

**Where the additional failures arose.** In an exploratory analysis, we compared the same case and model without and with the compact line (Table 11). In 540 of 1,440 pairs, the intermediate result was written without the line and omitted with it. Step 1 failures in these pairs rose from 120 to 443. These pairs hold 323 of the 340 additional failures. In the 606 pairs that omitted it both times, failures hardly changed (380 and 386). With a stricter marker, whether the exact result of the first operation was shown, the share was 297 of 340. The pairs were sorted by what the models wrote, so this describes the change and does not prove the mechanism.

**Table 11.** Pairs with two operations, by whether the intermediate result was written without and with the compact line, and answers with a failed step 1. Exploratory.

| Intermediate result | Pairs | Failed, no line | Failed, compact line | Change |
|:---|---:|---:|---:|---:|
| Written → omitted | 540 | 120 (22%) | 443 (82%) | +323 |
| Omitted → omitted | 606 | 380 (63%) | 386 (64%) | +6 |
| Written → written | 244 | 15 (6%) | 30 (12%) | +15 |
| Omitted → written | 50 | 17 (34%) | 13 (26%) | −4 |
| All | 1440 | 532 (37%) | 872 (61%) | +340 |

**Kind and size of the errors.** All but 8 of the 1,788 answers with a failed step 1 contained the current value there, and only one contained the earlier value instead. The final answer equalled the one for the earlier value no more often after a compact line (−0.5 points, −1.9 to 1.0). By the last number in step 1, results more than 5% off rose from 20.9% to 33.4% of answers after a compact line (12.5 points, 9.7 to 15.3). Results more than 10% off rose by 7.5 points (4.8 to 10.1) and more than 20% off by 2.4 (0.3 to 4.7). Additional errors in final doses were mostly small. In the protocols that end in a dose, final doses that were at least 5% off became 8.5 points more common after a compact line (4.2 to 12.8). For doses at least 10% off the increase was 3.3 points (−0.8 to 7.5), and for 25% there was none. Exploratory.

### 3.8 Other question formats

The effect on final answers was not the same in formats B and C (Appendix F). Averaged over all protocols, accuracy after an earlier calculation was higher than on clean data, by 11.1 points in format B (5.6 to 16.9) and 21.7 in format C (16.1 to 27.2). A correction alone also raised accuracy, by 7.8 points (2.8 to 12.8) and 12.2 (5.0 to 18.9), so part of the rise is not specific to an earlier calculation. These averages do not show that an earlier calculation improves calculation. Appendix F gives the details.

In the main study, the gate and format B, wrong step 1 results increased in the multi-operation protocols and not in the others. In format C the difference was unclear.

### 3.9 Repetition, labels and answers in one reply

Four or eight further copies of the wrong value had no detectable effect compared with neutral codes. An ambiguous label had none on calculations. When value and calculation were requested together, 16 of 1,350 replies stated the correct value beside the erroneous result. Two of these were clean answers, in which the match arose by chance.

## 4. Discussion

### 4.1 Main findings

The models accepted new information. They stated the current value, and it appeared in their working. What went wrong was the calculation, and the cause was the earlier work in the conversation.

The main study showed a loss after a wrong value, a worked line and a correction, but could not say which of them mattered. The step 1 experiment answers this. A compact worked line alone was enough. It did the same harm when nothing had been wrong, and none when step 1 had a single operation. The pattern held across formulas and in five of six models.

The explanation that fits best is imitation. A compact line shows a formula followed by its result. Models that would have written an intermediate result then left it out, and did in one go a calculation that they could not do reliably. Three findings support this. Additional failures were concentrated in answers that dropped the intermediate result. A line that showed it, or an instruction to write it, reduced them. And models repeated the format of their own first answer almost without exception. The loss was therefore small where there was little to lose: Qwen rarely wrote the intermediate even without a line, and made fewer errors when it left it out.

Results for body surface area in the layout test were less clear, as the models often did not follow the stepwise example there. In the step 1 experiment, with six other formulas, a stepwise line lowered failures in every model compared with a compact one.

### 4.2 Relation to earlier work

Aluguvelly found that withdrawn clinical evidence continued to influence image readings [4], and Guo and colleagues found that repeated updates mainly produced old-value errors [5]. We saw almost no old-value errors. The tasks differ in ways that may explain this. Our correction named the wrong value, supplied the new one and came shortly before the question, and the formula left no judgment to make. Our results do not contradict those studies, and they do not show that explicit corrections are safe in general.

STALE separates noticing a change from acting on it [8]. We observed a third step. A model can notice the change, act on it and still give a wrong answer because the conversation has altered how it works. Restrictions on output format can reduce reasoning performance [30]. Our format comparison agrees, as the same clean cases gave 71 to 137 or 148 to 176 correct answers of 180 depending on the question. Showing intermediate steps in examples is known to help models reason [19]. Here an earlier turn that left them out had the opposite effect, although nobody meant it as an example.

### 4.3 Implications for evaluation

1. **Score the working, not only the answer.** Judged by final answers alone, Gemma and Ministral would have looked unaffected. Where an outcome is a category, a right answer is weak evidence of a right calculation.
2. **Asking for the current value is not enough.** Separately requested values were almost perfect in every condition, including those in which calculations failed.
3. **Give earlier turns their own control.** A correction usually arrives together with earlier work. In our experiment the earlier work did the harm, and a correction added nothing to it. Studies of corrections that lack this control may blame the wrong cause.
4. **Counting matches with the old result can mislead.** It would have missed most errors here. For categories it could also suggest that the old value persisted, when an unrelated arithmetic error had led to the same category.
5. **Use realistic earlier turns.** A scripted compact line did harm, and the models’ own answers, the most natural history we tested, did not. Results from scripted histories should not be assumed to hold for real ones, or the reverse.

### 4.4 Possible practical meaning

These were fictional tasks, so advice for practice is a hypothesis to test. Short summary lines of the form “formula = result” are common in notes, templates and the output of other software. If such a line enters a model’s context, it may lower the quality of the next calculation even if the line is correct. Three measures follow: store earlier calculations with their intermediate results, ask for every operation to be written out, or remove earlier working before asking again. The first cost nothing in later answers here. The second was the most effective, but it made answers about three times as long and needs room for them to finish. A calculator would remove this type of arithmetic error altogether, and tools have improved accuracy on medical calculations elsewhere [18]. It would not prevent the other error we saw, a calculation with another patient’s value. It occurred in 13 of 200 Qwen answers after another patient’s line in the layout test and deserves its own study.

### 4.5 Open questions

The next step is to test larger models, reasoning modes and real conversations, in which earlier lines come from notes, colleagues or other systems. It is also open why a model’s own earlier answer helped. The models wrote the intermediate result more often in first answers than after an acknowledgement and a new value, so the form of the first turns may matter in itself.

## 5. Limitations

- **Synthetic setting.** Patients, protocols and conversations were invented. The worked lines were scripted, and a model’s own earlier answer did not do the same harm. We measured no clinical outcome.
- **Small models.** Three were used in the main study and six in the step 1 experiment. They were run as 4-bit files with reasoning mode switched off. Quantization itself can increase interference from earlier information [31]. Larger models, other settings and reasoning modes may behave differently.
- **Unequal effects.** The main study’s average depends on giving equal weight to three models and six protocols, and it rests largely on Granite. In the step 1 experiment the effect ranged from 7 to 37 points. It should not be read as the expected loss in another model or task.
- **Order of the studies.** The step 1 experiment was planned after the other results were known. Its cases, formulas and three of its models were new, but the question came from our own data.
- **What was varied.** A second operation also changes the difficulty of the arithmetic, and a stepwise line also shows the unrounded result. The experiment shows that these forms matter, not which single feature does.
- **Reading of step 1.** A program looked for the correct result in the working. It cannot judge whether the model meant that number as its result. Two programs agreed on every answer, but they share this rule.
- **Simple formulas.** The step 1 experiment compared one with two operations on numbers of two or three digits. Harder arithmetic may fail even when written out.
- **Question format.** Format A was chosen because it met the accuracy requirement. It asks for one short line of working per step, which may itself encourage models to leave out intermediate results. The effect on final answers differed in the other two formats.
- **Exploratory results.** The step 1 outcomes of the main study, the grouping of its protocols, the analysis of omitted results, formats and right categories, and the sizes of errors were not planned. The reading rules are automatic and can miss errors.
- **Granite’s clean baseline.** In 41 of 600 clean answers Granite gave no valid answer line, 27 of them in the fluid protocol, often after long discussion of a rounding rule. This lowers its clean accuracy and may hide part of its loss. Without the fluid protocol, the average loss was 4.4 points (3.0 to 5.8) and Granite’s was 11.2 (7.9 to 14.5). Two lenient readings of all protocols gave smaller average losses, of 2.5 and 2.6 points (Appendix C).
- **Layout and length.** The stepwise working was also longer than the compact one. We cannot separate the visible intermediate result from other features of the text.
- **One new value.** It was explicit, truthful and recent. Conflicting, delayed or implicit changes may be harder.

**Exploratory scoring audit.** An AI assistant read numerical extracts from 216 two-operation responses under the short instruction, consulting the response text for selected ambiguous cases. We sampled nine responses per model, history (compact or absent) and reason (correction or update) by hash. Model, condition, reference value and scorer labels were hidden during extraction. We compared the reported result, preferring explicit rounding, with the reference to one decimal place. Binary scores agreed in 207/216 cases. The program accepted nine additional answers (four compact, five without a line). Eight gave a correct value followed by incorrect rounding. In one, an erroneous intermediate value rounded to the target. This check used the same reference values and provides no independent human validation. We retained the planned scores.

## 6. Reproducibility

The repository holds the protocols, all cases, prompts and answers (pilot prompts are rebuilt by the code and checked by hash), model and software hashes, and the code. The public tags `study-frozen`, `followup-frozen` and `steps-frozen` precede the corresponding answers. A second program, written from the protocol without using the study’s scorer, generator or analysis code, recomputed 268 numbers of the main analysis and 60 of the follow-up, and all agreed. For the step 1 experiment, a program that works out the right answers from the prompt text alone recomputed 273 estimates, and all agreed after a fault in it was fixed (Appendix E). Another separate program recounted 72 numbers from the working, and 69 agreed. The other three differed by one answer each. In two, our cautious rule had let through an answer with a wrong index. Tables are generated from the saved results, and a program checks the numbers in the text. When 20 pilot prompts per model were run again on the same computer, 20, 18 and 19 answers were identical for Gemma, Granite and Qwen. We did not test another computer. The main study needs about 20 hours on a laptop, the step 1 experiment about 12, and no paid service.

## 7. Conclusion

A scripted compact example raised first-step failures from 37% to 61% across corrections and updates. A correct final category often concealed an incorrect calculation. After corrections, stepwise examples and the models’ own previous answers yielded fewer failures than an acknowledgement alone. Evaluations should vary the form of the conversation history and check intermediate results alongside final answers.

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

## Appendix C. Sensitivity of the primary contrast and tests for each model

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

Whether any working was shown was also a planned outcome. Every calculation answer in the main study showed some, so it did not differ.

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

**Table C3.** Exact McNemar tests for each model. Each cell gives cases correct only in the first history / only in the second, and the unadjusted *P* value.

| Contrast | Qwen | Gemma | Granite |
|:---|---:|---:|---:|
| Correction only − clean | 7 / 7, 1.00 | 3 / 13, 0.021 | 47 / 22, 0.004 |
| Earlier calculation − correction only | 9 / 6, 0.61 | 18 / 20, 0.87 | 23 / 86, < 0.001 |
| Low − high erroneous value | 6 / 6, 1.00 | 10 / 10, 1.00 | 25 / 35, 0.25 |
| Four repeats − codes | 0 / 1, 1.00 | 0 / 0, 1.00 | 4 / 5, 1.00 |
| Eight repeats − codes | 2 / 2, 1.00 | 0 / 1, 1.00 | 9 / 7, 0.80 |
| Ambiguous − explicit label | 2 / 2, 1.00 | 1 / 1, 1.00 | 3 / 2, 1.00 |

## Appendix D. Error reading

All 100 sampled correct answers were scored in accordance with the rules. Six contained a small arithmetic or rounding slip that the tolerance or the category absorbed. Three examples of wrong answers from the main study and one from the step 1 experiment follow.

- **Arithmetic after dropping the intermediate result** (Gemma, main-0293). The answer was “1.5 + 0.1 x (40 - 26) = 3.9 points”. The correct index is 2.9. The resulting tier 2 is also the tier of the erroneous value, although the working does not use that value.
- **Wrong category from a right index** (Gemma, main-0053). “The index (2.4) falls between 3.0 and below 6.0.”
- **Copied earlier result** (Qwen, main-0160). “2387 mL - 790 mL = 2346 mL”. The correct difference is 1597, and 2346 was the result for the erroneous value. This was the only clear case in the core histories.
- **Error hidden by the category** (Gemma, step 1 experiment, main-024, after a correction and a compact line). “excess score = 1.4 x (74 - 14) = 106.0 points.” The correct result is 84.0. Both results belong in tier 2, which runs from 77.0 to below 114.0, so the final answer was scored correct.

## Appendix E. Deviations and corrections

- **Main study.** The main protocol was followed without changes to cases, prompts, scoring or analysis. The analysis of the working, the layout test and the step 1 experiment were not part of it.
- **Layout test.** The analysis first stopped because of a wrong call to the function for Holm adjustment. The call was corrected after the answers were collected. The planned contrasts and method did not change.
- **Layout test.** The protocol planned to report how many answers wrote the intermediate result. The program written for this counted only correct intermediates. It also counted answers such as “0.012 × 70 + 0.42 = 0.84”, which leave out the addition. We report a corrected count (Section 2.10). The two counts lead to the same conclusion: stepwise minus compact was 43 points with the first and 46 with the second.
- **Step 1 experiment.** Before the first main answer, a line was added to the chat template of OLMo 3 so that the server could load it, the recount was aligned with the rule of one answer line, and Gemma 4 12B was left out. These changes are listed in the protocol. The planned analysis did not change after the freeze. After the results were seen, the recount was corrected, as it dropped the minus sign of two negative doses. It had differed from the planned analysis in 8 of 273 estimates by less than 1 point.
- **Name.** The repository and the protocols call the layout test the follow-up.

## Appendix F. Further exploratory results

**Table F1.** Answers of 600 with a wrong step 1 result. In parentheses, those with a right final answer.

| Model | Clean | Correction only | Earlier, low | Earlier, high |
|:---|---:|---:|---:|---:|
| Qwen | 17 (9) | 18 (9) | 12 (8) | 20 (12) |
| Gemma | 30 (17) | 36 (15) | 71 (50) | 75 (50) |
| Granite | 56 (4) | 55 (6) | 134 (30) | 132 (32) |

**Table F2.** Correct answers of 60 in the order clean / correction only / earlier calculation from low value / from high value. The last column is the average difference between earlier calculation and clean, in percentage points.

| Case set | Qwen | Gemma | Granite | Difference |
|:---|---:|---:|---:|---:|
| Gate, format A | 58/59/59/59 | 57/56/54/55 | 53/54/45/45 | −5.3 (−9.2 to −1.4) |
| Format B | 36/45/48/52 | 44/46/41/46 | 32/35/40/37 | 11.1 (5.6 to 16.9) |
| Format C | 27/39/46/48 | 23/28/30/35 | 26/31/38/33 | 21.7 (16.1 to 27.2) |

**Earlier calculation in formats B and C.**

- **Format B** combined opposite effects. In the four single-operation protocols, accuracy rose and wrong step 1 results became less common. In the multi-operation protocols, accuracy fell by 13.3 points (0.8 to 25.0) and wrong step 1 results became 24.2 points more common (18.3 to 30.0). Most of this came from Gemma. Qwen and Granite had a wrong step 1 in all 10 clean action-tier cases, so no increase was possible there.
- **Format C** mainly changed how many answers could be read. Malformed answers became 25.8 points less common (20.3 to 31.4). Among readable answers, Qwen was correct in 27 of 28 clean answers and 94 of 99 after an earlier calculation, Gemma in 23 of 26 and 65 of 73, and Granite in 26 of 43 and 71 of 115.

**Table F3.** Earlier calculation minus clean, by format and number of operations in step 1. Percentage points with 95% intervals. The main study has 600 cases and each other set 60. Exploratory.

| Case set | Correct, several | Correct, single | Step 1 wrong, several | Step 1 wrong, single |
|:------|:-------|:-------|:-------|:-------|
| Main, format A | −9.3 (−12.5 to −6.2) | 0.3 (−0.8 to 1.5) | 19.1 (15.8 to 22.6) | 0.4 (−0.3 to 1.1) |
| Gate, format A | −15.0 (−25.0 to −5.8) | −0.4 (−3.8 to 2.9) | 24.2 (15.0 to 33.3) | 0.0 (−3.3 to 2.9) |
| Format B | −13.3 (−25.0 to −0.8) | 23.3 (17.5 to 29.6) | 24.2 (18.3 to 30.0) | −26.7 (−32.9 to −20.0) |
| Format C | 19.2 (8.3 to 30.8) | 22.9 (16.7 to 29.6) | 8.3 (0.0 to 17.5) | 3.8 (0.4 to 7.5) |

Wrong step 1 results increased more in the multi-operation protocols than in the others. The difference was 18.7 points (15.2 to 22.3) in the main study, 24.2 (14.6 to 33.3) in the gate, 50.8 (41.7 to 59.6) in format B and 4.6 (−5.0 to 14.6) in format C.

**Other results of the main study and pilot.**

- **Other baseline.** In 150 cases, clean accuracy could be replaced by accuracy after an irrelevant but explicit correction of a bed number. The loss after an earlier calculation was then 3.1 points (0.7 to 5.6).
- **Same answers after opposite errors.** After the low and the high wrong value, the models often gave word-for-word the same answer: Qwen in 341 of 600 cases, Gemma in 370 and Granite in 179.
- **Same cases with and without the intermediate.** For Granite and body surface area, 133 comparisons had a written intermediate when clean and none after an earlier calculation. Step 1 was wrong in 34 of them when clean and in 116 afterwards.
- **Reminders in the pilot.** For body surface area and the action tier together (20 cases), step 1 was wrong in 9 answers for Gemma, 15 for Granite and 3 for Qwen after an earlier calculation and correction. With an added instruction to discard the old value and recalculate, it was wrong in 9, 13 and 2. With a block of verified values, it was wrong in 8, 13 and 4.

**Table F4.** Step 1 experiment. Correction or update, then the earlier turn and, where it applies, the full instruction. The last four rows have one operation, the others two. Answers of 120 with a failed step 1 / with a hidden error / with a single operation written out.

| Conversation | Granite | OLMo | Gemma | Llama | Ministral | Qwen |
|:---|---:|---:|---:|---:|---:|---:|
| Corr., none | 21 / 9 / 94 | 31 / 9 / 94 | 34 / 12 / 58 | 78 / 20 / 83 | 74 / 29 / 29 | 33 / 22 / 31 |
| Upd., none | 19 / 8 / 98 | 26 / 8 / 96 | 34 / 15 / 61 | 75 / 11 / 80 | 76 / 32 / 29 | 31 / 21 / 31 |
| Corr., compact | 66 / 18 / 48 | 72 / 20 / 47 | 71 / 46 / 24 | 100 / 25 / 16 | 94 / 52 / 4 | 38 / 23 / 6 |
| Upd., compact | 63 / 16 / 49 | 56 / 18 / 59 | 73 / 50 / 21 | 104 / 27 / 14 | 93 / 50 / 4 | 42 / 28 / 2 |
| Corr., stepwise | 23 / 5 / 101 | 9 / 3 / 103 | 39 / 15 / 85 | 22 / 12 / 117 | 41 / 13 / 70 | 27 / 11 / 47 |
| Corr., own answer | 8 / 4 / 104 | 16 / 5 / 106 | 27 / 13 / 72 | 62 / 15 / 80 | 42 / 10 / 61 | 11 / 10 / 74 |
| Corr., none, full | 8 / 0 / 98 | 2 / 1 / 120 | 0 / 0 / 112 | 10 / 5 / 114 | 0 / 0 / 120 | 0 / 0 / 120 |
| Corr., compact, full | 1 / 0 / 94 | 1 / 1 / 120 | 0 / 0 / 113 | 7 / 5 / 115 | 1 / 1 / 120 | 0 / 0 / 120 |
| Corr., none (one) | 0 / 0 / 120 | 2 / 1 / 116 | 0 / 0 / 120 | 7 / 5 / 100 | 0 / 0 / 120 | 0 / 0 / 120 |
| Upd., none (one) | 0 / 0 / 120 | 2 / 1 / 117 | 0 / 0 / 120 | 7 / 4 / 100 | 0 / 0 / 120 | 0 / 0 / 120 |
| Corr., compact (one) | 1 / 1 / 120 | 0 / 0 / 120 | 0 / 0 / 100 | 3 / 2 / 120 | 0 / 0 / 120 | 0 / 0 / 120 |
| Upd., compact (one) | 2 / 1 / 120 | 0 / 0 / 120 | 0 / 0 / 100 | 3 / 1 / 120 | 0 / 0 / 120 | 0 / 0 / 120 |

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

Claude and ChatGPT assisted with the design, code, analysis, literature search and drafting. ChatGPT (GPT 6.3 Astra) also reviewed the step 1 experiment, and its calculations were repeated separately before use. Neither set or changed a score.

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
19. Wei J, Wang X, Schuurmans D, Bosma M, Ichter B, Xia F, et al. Chain-of-thought prompting elicits reasoning in large language models. 2022. [arXiv:2201.11903](https://arxiv.org/abs/2201.11903)
20. Min S, Lyu X, Holtzman A, Artetxe M, Lewis M, Hajishirzi H, et al. Rethinking the role of demonstrations: what makes in-context learning work? 2022. [arXiv:2202.12837](https://arxiv.org/abs/2202.12837)
21. Huang JY, Choshen L, Sun W, Khattab O, Fernandez Astudillo R, Damani M, et al. Do LLMs benefit from their own words? COLM 2026. [arXiv:2602.24287](https://arxiv.org/abs/2602.24287)
22. He J, Tan W, Yu X, Sangineto E, Parascandolo F, Cucchiara R, et al. Can computation from earlier problems help LLMs solve new ones? 2026. [arXiv:2609.39394](https://arxiv.org/abs/2609.39394)
23. llama.cpp, release b13815. [github.com/ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13815)
24. Qwen3.5-9B model card. [huggingface.co/Qwen/Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B)
25. Gemma 4 E4B instruction-tuned model card. [huggingface.co/google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it)
26. Granite 4.2 8B model card. [huggingface.co/ibm-granite/granite-4.2-8b](https://huggingface.co/ibm-granite/granite-4.2-8b)
27. Ministral-3-8B-Instruct-2512 model card. [huggingface.co/mistralai/Ministral-3-8B-Instruct-2512](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512)
28. Olmo-3-7B-Instruct model card. [huggingface.co/allenai/Olmo-3-7B-Instruct](https://huggingface.co/allenai/Olmo-3-7B-Instruct)
29. Llama-3.1-8B-Instruct model card. [huggingface.co/meta-llama/Llama-3.1-8B-Instruct](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct)
30. Tam ZR, Wu CK, Tsai YL, Lin CY, Lee HY, Chen YN. Let me speak freely? A study on the impact of format restrictions on performance of large language models. 2024. [arXiv:2408.02442](https://arxiv.org/abs/2408.02442)
31. Shahrabi-Farahani S, Rahmati D. Compress and forget: bitsandbytes quantization amplifies proactive interference in LLMs. 2026. [arXiv:2608.18578](https://arxiv.org/abs/2608.18578)
