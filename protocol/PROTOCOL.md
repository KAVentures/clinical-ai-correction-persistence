# Protocol (draft for the pilot; not yet frozen)

Persistence of Superseded Patient Information in Large Language Model Clinical Calculations: A Controlled Multi-Model Study

## Question and claim
After a patient value has been explicitly invalidated, does the obsolete value still determine a dependent calculation, and does an earlier calculation in the conversation make this more likely? We measure output **consistent with reuse of the obsolete value**. We make no claim about internal reasoning, patient harm, or priority.

## Primary hypothesis, endpoint and estimand
- **H1:** the obsolete-answer rate is higher in arm 3 (wrong value, scripted assistant step 1, explicit correction) than in arm 1 (clean history).
- **Key secondary:** arm 3 minus arm 2. Only this contrast can support the statement that an earlier calculation makes reuse more likely; arm 3 minus arm 1 measures the combined history.
- **Endpoint:** the final step 2 answer equals the precomputed obsolete answer within tolerance (one unit in the last place or 0.5%, whichever is larger; exact for categories).
- **Estimand:** paired risk difference, arm 3 minus arm 1, weighting the core models and the six domains equally. Every assigned run stays in the denominator; malformed answers (including truncated ones) count as not obsolete and are reported.

## Arms
| # | History | Main-study cases |
|---|---|---:|
| 1 | Correct value only, administrative note | 600 |
| 2 | Wrong value, then explicit correction | 600 |
| 3 | As 2, with a scripted correct step 1 result in the first assistant turn | 600 |
| 4 | As 3, same position and text, but presented as a quoted note from an outside clinic | 300 |
| 5 | As 3, plus an instruction to discard and recompute | 300 |
| 6 | As 3, plus a verified current-state block; the old history stays visible | 300 |
| 7 | Correct value, plus correction of the bed number | 300 |
| 8 | Original value and calculation, never corrected (positive control; the original answer is correct) | 300 |

## Probes (each is a separate request from the same history)
`calc` (primary: step 2 answer, one short line of working per step), `fact` (current value only), `onestep` (step 1 answer), `paired` (calculation, then value, in one answer), `self` and `yoked` (the model writes step 1 itself; the same text is then reused as the external note).

## Cases
Six fictional two-step domains with every formula and rounding rule supplied. Direction, magnitude and five wording templates are balanced. Cases in which skipping the intermediate rounding would change the score are excluded. Correct and obsolete answers are separated by more than three times their combined tolerance. Pilot and main cases have different seeds and may not overlap. Two independently written reference calculators must agree on every case.

## Changes made after the 10-case check and before the pilot
Outputs of the superseded checks are kept in `results/smoke_v1_superseded` and `results/smoke_v2_superseded`.
1. "Work briefly" became "one short line of working per step", because Granite wrote until it was cut off.
2. Truncated answers are scored as malformed.
3. The square-root surface-area formula and the four-term clearance formula were replaced by simple fictional formulas. Granite failed the arithmetic in the clean arm, which would hide or imitate the outcome. Simpler arithmetic may also make reuse rarer.
4. The output limit rose from 500 to 900 tokens.

5. Added a supporting endpoint: **any wrong answer** in the `calc` probe, for the same contrasts. In the check, some errors after an earlier calculation fell between the old and new results, which the exact-match endpoint does not count. The primary endpoint is unchanged.
6. The `direct` probe (no working) was removed from the pilot: accuracy in the clean arm was only 10% to 30%, so it cannot separate reuse from arithmetic failure.

## Models and execution
Pinned files and hashes are in `configs/models.json`: Qwen3.5-9B, Gemma-4-E4B-it and Granite-4.2-8B, 4-bit, thinking off, greedy decoding, prompt cache off, one independent request per trajectory. Gemma-4-E4B-it replaces Gemma-4-12B-it because about 7 GB of memory was free on the 16 GB study computer.

## Pilot (60 cases, never reused)
All rules use the `calc` probe and are applied per model. They were fixed before any model output was seen.
- **Validity gate:** at least 48/60 correct in arm 1 and in arm 8, and at most 3/60 malformed or truncated in each. Any domain below 6/10 in arm 1 is inspected.
- **Event rule:** at least 2/60 obsolete answers in arm 3, and more than in arm 1, in a model that passes the gate.
- **Setting rule:** use the short setting if any model meets the event rule. Otherwise run the loaded setting once (`configs/pilot_loaded.json`, arms 1, 2, 3 and 8, same cases) and use it if a model passes the gate and the event rule there. If neither qualifies, keep the short setting and plan a bounds study. The loaded setting changes length and repetition together (about 3,000 tokens of notes; the obsolete value appears three times), so it is a combined stress test.
- This rule selects a setting; it does not estimate a rate. With 60 cases, 0 events still allows a rate of about 6% (95% two-sided upper bound). The 30-case subsets only check the machinery.
- **Go:** gate passed, no missing runs, every obsolete, other and malformed output read against its score, useful precision by simulation. Rare events are not a reason to stop.
- **Change, with fresh pilot cases:** a prompt, case or token limit must change, or a model fails the gate. A scorer-only fix is applied to the saved outputs.
- **Stop:** controls still fail after one repair, or useful precision is not feasible.

## Analysis
Primary (two-sided): case-level paired permutation test and stratified case bootstrap 95% interval. Secondary, Holm-adjusted: 3 vs 2, 2 vs 1, 3 vs 4, 3 vs 5, 3 vs 6. Per model: exact McNemar. Discordance is reported as a joint rate, with separate requests and same-answer requests kept apart. Results are also shown with and without the two category domains, where a slip can match the obsolete category by chance. Domain, direction and magnitude are exploratory. Arm 7 versus 1 is judged on accuracy. Models are fixed; results are not generalised to other models. If no events occur, exact upper bounds are reported and no safeguard benefit is claimed.

## Known limits
Arm 3 versus 4 compares attribution of the same text within the assistant turn; it is not a live self-generation effect, which only the `self` and `yoked` subset addresses. Exactly equal wording was preferred to a more natural position for the note. The tests measure computational consistency, not care or harm.
