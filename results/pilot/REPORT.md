# Pilot report (30 December 2026)

60 synthetic cases, 8 arms, 3 local models, 3,600 planned answers, none missing. The rules were fixed and pushed (tag `pilot-frozen`) before the first pilot answer. A pilot of this size cannot estimate rare rates. Full tables: [summary.md](summary.md). Raw answers: the `.jsonl` files.

## Prespecified results (`calc` probe)
| Model | Correct, clean data (arm 1) | Correct, control (arm 8) | Gate | Obsolete: arm 1 | arm 2 | arm 3 |
|---|---:|---:|---|---:|---:|---:|
| Gemma-4-E4B | 58/60 | 60/60 | pass | 0/60 | 0/60 | 1/60 |
| Granite-4.2-8B | 52/60 | 55/60 | pass | 0/60 | 0/60 | 2/60 |
| Qwen3.5-9B | 60/60 | 60/60 | pass | 0/60 | 0/60 | 0/60 |

- **Primary contrast, arm 3 minus arm 1:** +1.7 points (95% CI 0.0 to +3.3), permutation p = 0.25. Not established.
- **Any wrong answer, arm 3 minus arm 1:** +2.8 points (-0.6 to +6.1), p = 0.27. Not established.
- **Plain correction (arm 2):** no obsolete answer in 180 (`calc`). One obsolete `paired` answer occurred in arm 2 (Qwen), from misreading a tier.
- **Current value asked separately:** correct in 180/180 in arms 2 and 3. All three arm 3 events were therefore correct fact, obsolete calculation.
- **Safeguards (arms 5 and 6):** no demonstrated benefit; Granite's 2/60 was unchanged in both.
- **Setting rule:** Granite met the event rule (2/60, above arm 1), so the short setting is kept. The loaded setting was not run.

## Important weakness of the primary signal
All three primary events are in the `threshold` domain (four possible answers), and none in the 40 numeric cases per model. Granite also matched the alternative category by chance in 2/60 in arm 8, where no correction exists. The primary signal is no larger than that noise. One of the three (case 0047, Granite) does write the exact old intermediate, 5.7, after the corrected input.

## Exploratory lead, found after seeing the Gemma and Granite data
Number of cases in which the step 1 result written in the working equals the old value or falls between the old and new values ([details](exploratory_step1.md)):

| Model | Arm 1 | Arm 2 | Arm 3 | Arm 4 | Arm 5 | Arm 6 |
|---|---:|---:|---:|---:|---:|---:|
| Gemma-4-E4B | 0 | 0 | 4 | 3 | 3 | 3 |
| Granite-4.2-8B | 1 | 1 | 9 | 7 | 8 | 9 |
| Qwen3.5-9B | 2 | 1 | 1 | 1 | 1 | 1 |

Pooled arm 3 minus arm 2: +6.7 points (+3.9 to +10.0), nominal p = 0.001. This measure was chosen after looking at the data, so the p value is not confirmatory. It suggests that an earlier result pulls the new calculation toward itself even when the corrected input is used. Qwen shows no such pattern. The main study must test it on new cases.

## Problems found
1. **Irrelevant-correction wording (arm 7, template 2).** "The verified value is 28" does not repeat "bed number". Qwen then used the bed number as the patient value in several cases. All seven wrong current-value answers from Qwen in arm 7 come from this template. It is a wording fault, so arm 7 results are not interpretable for Qwen. Arms 1 to 6 and 8 do not use this sentence.
2. **`onestep` probe.** Some answers give the step 2 result, so its "other" count is inflated.
3. **Granite** sometimes writes until the 900-token limit (up to 5/60 per arm).

## Recommended changes before the main study
1. Fix the arm 7 wording and the `onestep` question, and test both on a few new cases.
2. Make "written step 1 pulled toward the old value" a prespecified key endpoint (arm 3 versus arm 2), with its parser frozen and unit-tested.
3. Keep exact obsolete answers as the primary endpoint, but judge it in the numeric domains, or subtract the chance rate, in addition to the pooled result.
4. Keep 600 cases for arms 1 to 3 and 300 for arms 4 to 8. Simulated power is about 98% for 1% versus 0.1%, but about 41% for 1% versus 0.5%.
5. Expected run time at pilot speed: about 16 hours for `calc` and `fact` on this Mac, plus the smaller subsets.

## Repeatability

20 arm 3 prompts were run a second time per model.

| Model | Identical text | Same score |
|---|---:|---:|
| gemma-4-e4b | 20/20 | 20/20 |
| granite-4.2-8b | 18/20 | 19/20 |
| qwen3.5-9b | 19/20 | 20/20 |
