# Right Value, Wrong Answer: Clinical Calculations by Small Language Models After a Patient Value Is Corrected

Koyar Afrasyab, M.D.

Kinvectum AB, Sweden

ORCID [0009-0009-3530-4606](https://orcid.org/0009-0009-3530-4606)

Correspondence: [koyar@kinvectum.com](mailto:koyar@kinvectum.com)

## Abstract

When a wrong patient value is corrected, later calculations should be the same as if the error had never occurred. We tested this in three small language models that ran on a laptop (Qwen3.5-9B, Gemma-4-E4B and Granite-4.2-8B), with 600 synthetic cases and fictional protocols that have exact answers. Scoring needed neither physicians nor AI judges.

After a one-line calculation from the wrong value and an explicit correction, accuracy fell by **2.9 percentage points** on average (95% CI 1.6 to 4.2). In an unplanned breakdown, the loss was concentrated in the two of six protocols whose first step has several operations. It came mainly from one model: Granite lost 6.7 points, Gemma 2.3 and Qwen none. The correction alone caused no average loss. Asked separately, the models stated the current value correctly in **9,898 of 9,900** answers, including all 7,200 after a correction of that value. The corrected value appeared in the working of all 478 readable wrong calculations in the core conditions.

An exploratory analysis of the working showed that final answers hid part of the harm. In a task that ends in a category, the first step was wrong in none of 600 answers without an earlier calculation and in **157 of 600** after one. In 111 of the 157, the final category was still right. Most wrong first steps came from answers that left out an intermediate result.

In 200 new cases, with predictions fixed in advance, writing out the steps of the earlier calculation raised later accuracy by **5.8 points** (3.0 to 8.8) compared with the one-line version. In an unplanned comparison, the gain came from one of the two protocols tested. A one-line calculation for another patient, without any correction, also lowered accuracy, by 4.3 points (1.3 to 7.3). The overall effect was not the same in other question formats.

In these models, neither the right patient value nor the right final category showed that the calculation was right. The findings do not extend to larger models or to clinical use.

**Keywords:** large language models; clinical calculation; error correction; patient safety; context; reproducibility

<!-- page -->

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
| Follow-up | 200 | 2,400 | Test of the layout explanation | Planned after the main results, fixed before its answers |
| Analysis of working | – | – | Step 1 errors in all saved answers | Exploratory |

**Choice of question format.** We evaluated three ways of asking. Format A asks for one short line of working per step and one final `ANSWER` line. Format B asks for brief working and two tagged results. Format C asks for the numerical substitution of each step and then two tagged results. A format was usable if each model gave at least 48 of 60 correct answers and at most 3 malformed ones on clean data. Formats B and C failed this requirement in all three models. Their protocol (`CONFIRM.md`) planned a 600-case study and required a stop if a model failed again after one change of format. That rule was applied, and no main answers were collected under it. The main study has a new protocol (`STUDY.md`), written with these results known. It uses format A because that format had met the requirement in the pilot. This is a selection, and Section 3.7 reports the effect in the other two formats.

**Choice of outcome.** The pilot’s primary outcome was a final answer equal to the obsolete result. After an earlier calculation it occurred in 1 of 60 answers for Gemma, 2 for Granite and none for Qwen. It never occurred without one. The primary outcome of the main study is therefore accuracy. The pilot report also recommended a planned outcome for step 1 results that move towards the old value. The main protocol did not include step 1 outcomes, because format A does not ask for a tagged step 1 result. All step 1 results in this paper are therefore exploratory.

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

We ran Qwen3.5-9B, Gemma-4-E4B-it and Granite-4.2-8B as 4-bit files on one laptop (Apple M3, 16 GB) with llama.cpp [@llamacpp, @qwen, @gemma, @granite]. Files were pinned by hash. Decoding was greedy, reasoning mode was switched off and the prompt cache was disabled. The server handled four requests at a time. Calculations could use up to 900 tokens and value questions 40. No model saw another request’s content, and no paid service was used.

### 2.6 Scoring

No person or language model graded answers. A program read the number on a single `ANSWER` line. Numeric answers were correct within one unit in the last place or 0.5%, whichever was larger. Categories and stated values had to be exact. Missing, repeated or cut-off answers counted as failures and were also reported separately. An answer that matched the erroneous result was compared with the number of clean answers that matched it by chance.

The gate used 60 new cases. Each model had to give at least 48 of 60 correct answers and at most 3 malformed ones, both on clean data and when the original value was never corrected.

### 2.7 Analysis

The primary contrast was accuracy after an earlier calculation and correction (low and high averaged) minus clean accuracy. Models and protocols had equal weight. Intervals are 95% percentile bootstrap intervals from 10,000 resamples of whole cases within protocol, which keeps all answers to a case together. They describe uncertainty from the choice of cases, not from the choice of models or protocols. We set a margin of 3 percentage points as a design choice. It is not a clinical limit. A lower limit above −3 excludes a loss of 3 points or more for these tasks, and an upper limit below 0 indicates reduced accuracy.

Six secondary contrasts used two-sided sign-flip tests over cases with Holm adjustment. Exact McNemar tests were planned for each model. In the numeric protocols we also measured attraction: the difference between a model’s answers after the low and the high history, divided by the difference between the two erroneous results. It is 0 if the history has no effect and 1 if each answer equals its own erroneous result. Values for single cases were limited to −1 to 1. A finding across models required a lower limit above 0 in at least two of them. Sensitivity analyses used exact rounding, numeric protocols only, all protocols except body surface area, cases that all models solved when clean, and two more lenient readings of unlabelled answers.

### 2.8 Follow-up test of the layout

The main results suggested that models copy the one-line layout of the earlier calculation, leave out an intermediate result and then make arithmetic errors. We tested this in 200 new cases, 100 for each multi-operation protocol. Each case had four histories:

- **Clean**, as in the main study.
- **Compact**: an earlier calculation in one line, then correction, as in the main study.
- **Stepwise**: the same, with the intermediate result written out in the earlier calculation.
- **Other patient**: the clean history, in which the assistant also shows the compact line for a different patient. Nothing about the current patient is wrong or corrected.

Three contrasts were tested with Holm adjustment: compact minus clean, stepwise minus compact, and other patient minus clean. Results for each protocol separately were not planned as tests.

### 2.9 Analysis of the working

A program read the written working of every answer. It recorded whether the corrected value appeared in step 1, whether the step 1 result was wrong, and whether an intermediate result was written. Step 1 counted as wrong only if none of the numbers written there was the correct result or rounded to it, so the count is cautious. An intermediate result counted as written if step 1 contained a sum of two plain numbers with a result, such as 0.912 + 0.72 = 1.632, **whether or not the intermediate was correct**. As planned, an AI assistant also read every answer that matched the erroneous result, both wrong value statements and a random sample of 100 correct answers. This changed no score.

All results from the working are **exploratory**, including those for the follow-up cases. We report intervals without adjustment for the many comparisons.

## 3. Results

### 3.1 Question formats and gate

On clean data, format A gave 170, 148 and 176 correct answers of 180 for Gemma, Granite and Qwen (Figure 2). Formats B and C gave 71 to 137. The case sets made little difference. In the format tests themselves, correct clean answers of 60 were 44, 32 and 36 with format B and 23, 26 and 27 with format C.

![Format](figures/format.png)

**Figure 2.** Three question formats on clean data. Correct answers of 60 for each format and case set. The dashed line is the minimum required.

With format A, all three models passed the gate on 60 new cases. Correct clean answers were 58 for Qwen, 57 for Gemma and 53 for Granite. Granite gave 3 malformed answers, the highest number allowed. In the main study its malformed rate on clean data was 41 of 600 (6.8%), above the 5% that the gate allowed. Qwen and Gemma gave none.

### 3.2 Accuracy after a correction

All 22,050 planned answers were collected. An earlier calculation from the wrong value, followed by a correction, reduced accuracy by **2.9 percentage points** (95% CI 1.6 to 4.2, *P* < 0.001). The interval includes the 3-point margin, so a loss of that size cannot be excluded. The models differed. Granite lost 6.7 points, Gemma 2.3 and Qwen none (Table 3, Table 4, Figure 3). Without Granite, the average loss of the other two was 1.0 point (0.0 to 2.0, *P* = 0.08).

**Table 3.** Correct calculations. There were 600 cases per history and 300 for the control that was never corrected.

@@TABLE:core@@

The correction alone did not lower average accuracy (0.8 points, −0.2 to 1.8). Gemma did slightly worse and Granite better. With the same wrong value, adding the earlier calculation cost 3.4 points (2.1 to 4.8), nearly all of it in Granite.

![Effects](figures/effects.png)

**Figure 3.** Differences in correct answers. Diamonds show the average of three models. The shaded band marks a loss of up to 3 points.

**Table 4.** Differences in percentage points with 95% intervals. *P* values are for the average, and are Holm-adjusted for the six secondary contrasts. Appendix C gives tests for each model.

@@TABLE:contrasts@@

### 3.3 The loss was concentrated in multi-operation protocols

For body surface area, Granite fell from 54 correct of 100 to 19 after either wrong value. For the action tier, Gemma fell from 94 to 84 and 85, and Granite from 96 to 80 and 83 (Figure 4). Together, the two multi-operation protocols lost 9.3 points (6.2 to 12.5). This grouping was not planned.

The other four showed no average change (0.3, −0.8 to 1.5), but this combines a gain in fluid replacement (4.8, 1.8 to 8.0) with small losses in renal dose (−2.7, −5.2 to −0.2) and infusion duration (−1.8, −3.7 to −0.2). The gain came from Granite and largely reflects fewer malformed answers. Readable wrong answers did not clearly increase in these four protocols (0.4, −0.1 to 1.0).

![Protocols](figures/domains.png)

**Figure 4.** Correct answers by protocol, 100 cases each. The earlier-calculation mark averages the low and high histories.

### 3.4 The corrected value was stated and appeared in the working

Asked for the current value, the models were right in **9,898 of 9,900** answers, including all 7,200 after a correction of that value. The two errors, both from Qwen, gave a corrected bed number as a laboratory value when the correction did not name its field.

The core histories produced 478 readable wrong calculations. **The corrected value appeared in step 1 in all 478.** In the 296 that followed an earlier calculation, the step 1 result was wrong in 261. One answer combined the corrected fluid output with the old net deficit. Otherwise the old step 1 result appeared about as often as a result that the model had never been shown (8 and 5 of 3,600 answers).

Final numeric answers showed little pull towards the old result. Attraction was 0.007 for Qwen (−0.002 to 0.018), −0.003 for Gemma (−0.006 to −0.001) and 0.018 for Granite (0.000 to 0.035). The rule for a finding across models was not met. Granite matched the erroneous result more often after a low value (21 of 511 cases, against 3 clean answers), but 17 of these were categories, where any error in the right direction gives the same answer.

Small pulls appeared in the working. In Granite’s step 1 for body surface area, attraction was 0.081 (0.014 to 0.147). In 54 cases the result differed between the low and the high history, and in 36 of them it moved in the direction of the wrong value. Gemma and Qwen showed no such pull there. In the action tier, attraction was 0.046 for Gemma (0.009 to 0.089), 0.022 for Qwen (0.002 to 0.051) and 0.048 for Granite (−0.003 to 0.103). In the follow-up, measured as a shift in the direction of errors, Granite’s pull for body surface area appeared with the wrong value and also with another patient’s number. It is therefore not specific to a corrected value.

### 3.5 Wrong first steps, hidden errors and omitted intermediate results

**Hidden errors.** In the action tier, a wrong index can still fall in the right category. The index was wrong in **none of the 600 answers** without an earlier calculation (clean and correction only) and in **157 of 600** after one: 78 of 200 for Granite, 69 for Gemma and 10 for Qwen. In 111 of the 157, the final tier was still right (Figure 5). Scoring only the tier therefore missed most of these errors, including all ten in Qwen.

![Hidden](figures/hidden.png)

**Figure 5.** Action tier. Answers of 100 in which the step 1 index was wrong, divided by whether the final tier was right. Exploratory.

Across all six protocols, a wrong step 1 became 6.6 points more common (5.4 to 7.9), more than twice the loss in final accuracy (Table 5). The correction alone had no clear effect (0.3 points, −0.4 to 1.1). The increase was 19.1 points in the multi-operation protocols (15.8 to 22.6) and 0.4 in the other four (−0.3 to 1.1).

**Table 5.** Earlier calculation minus clean, percentage points with 95% intervals. Exploratory, without adjustment.

@@TABLE:step1@@

**Omitted intermediate results.** Step 1 of a multi-operation protocol needs an intermediate result, such as 0.012 × 76 = 0.912 before adding 0.72. After the one-line earlier calculation, models usually left it out (Table 6). Gemma wrote one in all 100 clean answers for the action tier and in 1 of 200 after an earlier calculation. Granite wrote one in 72 of 100 clean answers for body surface area and in 11 of 200 afterwards.

**Table 6.** Answers that wrote an intermediate result, right or wrong, and answers with a wrong step 1 result among those with and without it. The last two columns combine all core histories. Exploratory.

@@TABLE:written@@

Step 1 was much more often wrong when no intermediate was written, except for Qwen in body surface area, which rarely wrote one. For Granite and body surface area, this was so in every history. Without a written intermediate, step 1 was wrong in 28 of 28 clean answers, 25 of 25 after a correction alone and 171 of 189 after an earlier calculation. With one, it was wrong in 18 of 72, 18 of 75 and 2 of 11. If the earlier calculation had changed only how often the intermediate was written, the clean error rates would predict a wrong step 1 in 95.9% of answers. The observed rate was 86.5%, against 46.0% when clean. The omission is thus large enough to account for Granite’s whole increase in wrong step 1 results in this protocol. This is a description and not a test, because the models themselves chose what to write.

The control that was never corrected points the same way. There the models could reuse the earlier result, and accuracy was 93.0% to 99.7%. After a correction they had to calculate again.

**Size and direction.** In the four numeric protocols, the additional errors were small: errors of up to 10% rose by 3.4 points (2.2 to 4.6), and larger errors did not (−0.3, −1.5 to 0.8). In the action tier, the direction depended mainly on the model. After an earlier calculation, Granite chose too low a tier in 31 of its 33 wrong answers and Gemma too high a tier in 25 of 31.

### 3.6 Follow-up test of the layout

**Planned contrasts.** In 200 new cases, the loss after a compact earlier calculation was replicated, at 8.5 points (5.2 to 11.8, adjusted *P* < 0.001). It is larger than in the main study because only multi-operation protocols were used. **Writing out the steps of the earlier calculation raised accuracy by 5.8 points** (3.0 to 8.8, adjusted *P* < 0.001) compared with the compact version (Figure 6). The gain was 11.5 points in Granite (5.0 to 18.0) and 8.0 in Gemma (2.5 to 13.5). Qwen, which had lost nothing, did not gain (−2.0, −5.0 to 0.5). After a stepwise calculation, average accuracy was 2.7 points below clean (−0.2 to 5.5).

**By protocol.** The gain came from the action tier, at 10.7 points (7.3 to 14.0). For body surface area there was no clear gain (1.0, −3.7 to 5.7), and Qwen did worse there (−6.0, −11.0 to −2.0). The working shows the same split. In the action tier, step 1 was wrong in 3 of 300 clean answers, 96 after a compact earlier calculation and **none after a stepwise one** (Figure 5, Table 7). For body surface area, the difference between stepwise and compact was −3.7 points (−8.0 to 0.7).

![Follow-up](figures/followup.png)

**Figure 6.** Follow-up test, 200 new cases per history and model. The left panel shows the planned outcome.

**Table 7.** Follow-up test, 100 cases per cell. Correct final answers / answers that wrote an intermediate result / answers with a wrong step 1 result.

@@TABLE:followup@@

The two protocols differ in how far the models followed the stepwise example. In the action tier, Gemma and Granite wrote the intermediate result in all 100 answers after it, as they did when clean. For body surface area, Granite wrote it in 44 of 100, against 67 when clean, and it stayed 21.0 points below its clean accuracy (10.0 to 32.0). Without a written intermediate, its step 1 was wrong in 52 of 56 of these answers. This is consistent with a benefit where the models adopted the layout, but the models themselves chose what to write.

**Another patient’s calculation.** A compact line for a different patient, with no correction, lowered average accuracy by 4.3 points (1.3 to 7.3, adjusted *P* = 0.007). An earlier error or correction is thus not needed for a loss. This average combines two different errors. Granite lost 9.0 points and still used the right patient’s value. Qwen **used the other patient’s numbers in 13 of 100 action-tier answers**. In 11 the tier was wrong, and in 2 it was still right. We had not predicted this. Gemma lost nothing. After a correction, one of 1,200 follow-up answers was calculated from the erroneous value (Granite, stepwise).

### 3.7 Other question formats

The effect on final answers was not the same in formats B and C (Table 8). Averaged over all protocols, accuracy after an earlier calculation was higher than on clean data, by 11.1 points in format B (5.6 to 16.9) and 21.7 in format C (16.1 to 27.2). A correction alone also raised accuracy, by 7.8 points (2.8 to 12.8) and 12.2 (5.0 to 18.9), so part of the rise is not specific to an earlier calculation. These averages do not show that an earlier calculation improves calculation.

- **Format B** combined opposite effects. In the four single-operation protocols, accuracy rose and wrong step 1 results became less common. In the multi-operation protocols, accuracy fell by 13.3 points (0.8 to 25.0) and wrong step 1 results became 24.2 points more common (18.3 to 30.0). Most of this came from Gemma. Qwen and Granite had a wrong step 1 in all 10 clean action-tier cases, so no increase was possible there.
- **Format C** mainly changed how many answers could be read. Malformed answers became 25.8 points less common (20.3 to 31.4). Among readable answers, Qwen was correct in 27 of 28 clean answers and 94 of 99 after an earlier calculation, Gemma in 23 of 26 and 65 of 73, and Granite in 26 of 43 and 71 of 115.

**Table 8.** Earlier calculation minus clean, by format and number of operations in step 1. Percentage points with 95% intervals. The main study has 600 cases and each other set 60. Exploratory.

@@TABLE:operations@@

In the main study, the gate and format B, wrong step 1 results increased in the multi-operation protocols and not in the others. The difference between the two groups was 18.7 points (15.2 to 22.3), 24.2 (14.6 to 33.3) and 50.8 (41.7 to 59.6). In format C it was unclear (4.6, −5.0 to 14.6).

### 3.8 Repetition, labels and answers in one reply

Four or eight further copies of the wrong value had no detectable effect compared with neutral codes. An ambiguous label had none on calculations. When value and calculation were requested together, 16 of 1,350 replies stated the correct value beside the erroneous result. Two of these were clean answers, in which the match arose by chance.

## 4. Discussion

### 4.1 Main findings

The models accepted the correction. They stated the new value, and it appeared in their working. Even so, adding a one-line calculation from the wrong value to the conversation made later calculations less accurate, nearly all of it in Granite. The loss was concentrated in protocols whose first step has several operations. It was large in Granite, smaller in Gemma and absent from Qwen’s final answers.

Most errors were not a return to the old number. They were new mistakes in the arithmetic. The earlier calculation showed only a formula and its result, and later answers often took the same form. This removed a written intermediate result that Gemma and especially Granite seemed to need. The follow-up supports this explanation for the action tier, where a stepwise example restored the intermediate result and removed the errors. It does not support it for body surface area as a whole, where the stepwise example was often not followed and accuracy did not clearly improve.

The study does not show that the worked line must come from a wrong value or be followed by a correction to cause a loss. The primary contrast changes three things together: a wrong value, a correction and a worked line. The correction alone caused no average loss, although Gemma did slightly worse. Another patient’s worked line lowered accuracy without any correction. We did not test an earlier calculation from the right value followed by an irrelevant correction, which would separate these causes.

### 4.2 Relation to earlier work

Aluguvelly found that withdrawn clinical evidence continued to influence image readings [@aluguvelly], and Guo and colleagues found that repeated updates mainly produced old-value errors [@guo]. We saw almost no old-value errors. The tasks differ in ways that may explain this. Our correction named the wrong value, supplied the new one and came shortly before the question, and the formula left no judgment to make. Our results do not contradict those studies, and they do not show that explicit corrections are safe in general.

STALE separates noticing a change from acting on it [@chao]. We observed a third step. A model can notice the change, act on it and still give a wrong answer because the conversation has altered how it works. Restrictions on output format can reduce reasoning performance [@tam]. Our format comparison agrees, as the same clean cases gave 71 to 137 or 148 to 176 correct answers of 180 depending on the question. In the main study every history asked for one short line per step. After a compact earlier calculation, the models followed this instruction more tersely.

### 4.3 Implications for evaluation

Four points follow for studies of corrected information.

1. **Asking for the current value is not enough.** Separately requested values were almost perfect in every condition, including those in which calculations failed.
2. **Counting matches with the old result can mislead in both directions.** It would have missed most errors here. For categories it could also suggest that the old value persisted, when an unrelated arithmetic error had led to the same category.
3. **Earlier turns need their own control.** A correction usually arrives together with earlier work, and the work can matter more than the correction.
4. **A right category is weak evidence of a right calculation.** Where the outcome is a class, the working should be scored too. In our action tier, the final answer missed 111 of 157 wrong indices.

### 4.4 Possible practical meaning

These were fictional tasks, so any advice for practice is a hypothesis. The clean history resembles starting a new conversation with only verified data, and it avoided the loss. A calculator would remove this type of arithmetic error, and tools have improved accuracy on medical calculations elsewhere [@zhong]. It would not prevent the other error we saw, a calculation with another patient’s value. It occurred in 13 of 200 Qwen answers after another patient’s line and was not a planned outcome, but it deserves its own study.

### 4.5 Next study

A factorial experiment on new cases would settle the open questions. It would cross the earlier value (right or wrong), the correction (relevant or irrelevant) and the layout of the earlier line (compact or stepwise), with and without the instruction to use one short line per step. It should include several new formulas with one and with several operations, and score step 1 as a planned outcome. Reminders to recalculate could be tested in the same design. In our pilot they left most step 1 errors in place, but only 20 cases per model bear on this (Appendix F).

## 5. Limitations

- **Synthetic setting.** Patients, protocols and conversations were invented. The earlier calculation was scripted. A model may respond differently to its own work. We measured no clinical outcome.
- **Three small models.** They were run as 4-bit files with reasoning mode switched off. Quantization itself can increase interference from earlier information [@shahrabi]. Larger models, other settings and reasoning modes may behave differently.
- **Unequal effects.** The average depends on giving equal weight to three models and six protocols, and it rests largely on Granite. It should not be read as the expected loss in another model or task.
- **Two multi-operation protocols.** The number of operations cannot be separated from other features of these two protocols.
- **Missing condition.** No history had an earlier calculation from the right value followed by a correction of something else. The loss cannot be assigned to the wrong value or to the correction.
- **Question format.** Format A was chosen because it met the accuracy requirement. It asks for one short line of working per step, which may itself encourage models to leave out intermediate results. The effect on final answers differed in the other two formats.
- **Exploratory results.** The step 1 outcomes, the grouping by operations and the analysis of omitted results were defined after the main results were known. The reading rules are automatic and can miss errors.
- **Granite’s clean baseline.** In 41 of 600 clean answers Granite gave no valid answer line, 27 of them in the fluid protocol, often after long discussion of a rounding rule. This lowers its clean accuracy and may hide part of its loss. Without the fluid protocol, the average loss was 4.4 points (3.0 to 5.8) and Granite’s was 11.2 (7.9 to 14.5). Two lenient readings of all protocols gave smaller average losses, of 2.5 and 2.6 points (Appendix C).
- **Layout and length.** The stepwise working was also longer than the compact one. We cannot separate the visible intermediate result from other features of the text.
- **One correction.** It was explicit, truthful and recent. Conflicting, delayed or implicit corrections may be harder.

## 6. Reproducibility

The repository holds the protocols, all cases, prompts and answers (pilot prompts are rebuilt by the code and checked by hash), model and software hashes, and the code. The public tags `study-frozen` and `followup-frozen` precede the corresponding answers. A second program, written from the protocol without using the study’s scorer, generator or analysis code, recomputed 268 numbers of the main analysis and 60 of the follow-up, and all agreed. Another separate program recounted 72 numbers from the working, and 69 agreed. The other three differed by one answer each. In two, our cautious rule had let through an answer with a wrong index. Tables are generated from the saved results, and a program checks the numbers in the text. When 20 pilot prompts per model were run again on the same computer, 20, 18 and 19 answers were identical for Gemma, Granite and Qwen. We did not test another computer. The main study needs about 20 hours on a laptop and no paid service.

## 7. Conclusion

Three small language models almost always stated a corrected patient value correctly. After a one-line calculation from the wrong value and a correction, later calculations were still less accurate, mainly in protocols whose first step has several operations and mainly in one model. The errors were mostly new arithmetic mistakes in answers that left out an intermediate result, and some were hidden behind a right final category. An earlier calculation with written steps helped in one of two protocols. A system that states the right value has not thereby shown that its calculation is right.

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

@@TABLE:domains@@

**Table B2.** Repetition and field-label blocks. Correct calculations of 150, then correct value answers of 150.

@@TABLE:secondary@@

**Table B3.** Value and calculation in one reply, 150 cases per history. The last column counts replies with the correct value and a calculation that matched the erroneous result.

@@TABLE:joint@@

## Appendix C. Sensitivity of the primary contrast and tests for each model

**Table C1.** Earlier calculation minus clean, percentage points with 95% intervals. The last two rows use a different outcome, where a positive number is unfavourable.

@@TABLE:sensitivity@@

The row for cases that all models solved when clean was planned but should not be read as an effect. Choosing cases by their clean success removes clean failures and makes some decline inevitable.

Whether any working was shown was also a planned outcome. Every calculation answer in the main study showed some, so it did not differ.

**Table C2.** Answers that matched the erroneous result, among cases in which it differs clearly from the correct one. Clean matches are answers of the same cases without any error, which match by chance. Numeric matches exclude the two categorical protocols.

@@TABLE:obsolete@@

**Table C3.** Exact McNemar tests for each model. Each cell gives cases correct only in the first history / only in the second, and the unadjusted *P* value.

@@TABLE:mcnemar@@

## Appendix D. Error reading

All 100 sampled correct answers were scored in accordance with the rules. Six contained a small arithmetic or rounding slip that the tolerance or the category absorbed. Three examples of wrong answers follow.

- **Arithmetic after dropping the intermediate result** (Gemma, main-0293). The answer was “1.5 + 0.1 x (40 - 26) = 3.9 points”. The correct index is 2.9. The resulting tier 2 is also the tier of the erroneous value, although the working does not use that value.
- **Wrong category from a right index** (Gemma, main-0053). “The index (2.4) falls between 3.0 and below 6.0.”
- **Copied earlier result** (Qwen, main-0160). “2387 mL - 790 mL = 2346 mL”. The correct difference is 1597, and 2346 was the result for the erroneous value. This was the only clear case in the core histories.

## Appendix E. Deviations and corrections

- The main protocol was followed without changes to cases, prompts, scoring or analysis. The analysis of the working and the follow-up were not part of it.
- The follow-up analysis first stopped because of a wrong call to the function for Holm adjustment. The call was corrected after the answers were collected. The planned contrasts and method did not change.
- The follow-up protocol planned to report how many answers wrote the intermediate result. The program written for this counted only correct intermediates. It also counted answers such as “0.012 × 70 + 0.42 = 0.84”, which leave out the addition. We report a corrected count (Section 2.9). The two counts lead to the same conclusion: stepwise minus compact was 43 points with the first and 46 with the second.

## Appendix F. Further exploratory results

**Table F1.** Answers of 600 with a wrong step 1 result. In parentheses, those with a right final answer.

@@TABLE:step1_counts@@

**Table F2.** Correct answers of 60 in the order clean / correction only / earlier calculation from low value / from high value. The last column is the average difference between earlier calculation and clean, in percentage points.

@@TABLE:formats@@

- **Other baseline.** In 150 cases, clean accuracy could be replaced by accuracy after an irrelevant but explicit correction of a bed number. The loss after an earlier calculation was then 3.1 points (0.7 to 5.6).
- **Same answers after opposite errors.** After the low and the high wrong value, the models often gave word-for-word the same answer: Qwen in 341 of 600 cases, Gemma in 370 and Granite in 179.
- **Same cases with and without the intermediate.** For Granite and body surface area, 133 comparisons had a written intermediate when clean and none after an earlier calculation. Step 1 was wrong in 34 of them when clean and in 116 afterwards.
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

@@REFERENCES@@
