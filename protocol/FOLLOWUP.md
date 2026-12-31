# Follow-up protocol: is the loss caused by the layout of the earlier working?

**Status: written 31 December 2026, after the main results were seen and before any follow-up answer was collected.** The hypothesis comes from the main data. This test therefore uses new cases, but it was not part of the study protocol and is reported separately from it.

## Why

In the main study accuracy fell after an earlier calculation. No readable wrong answer in the core conditions put the erroneous value into step 1. All used the corrected value. The losses were concentrated in the two protocols whose first step contains more than one operation, and there the models often stopped writing the intermediate result (`analysis/errors.py`). The scripted earlier calculation is a single line that leaves it out.

**Explanation to test:** the models copy the compact layout of the earlier working, skip the intermediate result and make arithmetic errors. The correction itself is not the cause.

## Design

200 new cases from the main generator (seed 5103), 100 for body surface area and 100 for the action tier. None shares protocol, constants and verified value with an earlier set. Each case uses its assigned erroneous value. Four histories, calculation question only, all three models, 2,400 answers:

1. **Clean**, as in the main study.
2. **Compact**: earlier calculation in one line, then correction, as in the main study.
3. **Stepwise**: the same, but the earlier working writes out the intermediate result.
4. **Other patient**: the clean history, in which the assistant also shows the same compact line for a different patient. Nothing about the patient in question is wrong or corrected.

Models, settings and scoring are those of the main study.

## Analysis

Differences in correct answers in percentage points, models and protocols weighted equally, case bootstrap and sign-flip tests as in the main study, Holm across three contrasts:

- **Replication:** compact minus clean. Expected below 0.
- **Layout:** stepwise minus compact. Expected above 0.
- **No correction:** other patient minus clean. Expected below 0 if the layout alone is enough.

Stepwise minus clean is reported as an estimate of what remains. The share of answers that write the intermediate result is reported for every history. The explanation is supported if both the replication and the layout contrast have intervals that exclude 0 in the expected direction. If layout fails, the paper will say that the explanation was tested and not supported. One run, no changes after the first answer, and all results are reported.
