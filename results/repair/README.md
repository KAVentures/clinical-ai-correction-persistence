# Feasibility stop, 30 December 2026

No confirmatory answers collected. The post-pilot amendment required at least 48 correct and at most three malformed clean final responses per model after one repair. Both trials are complete, each with 60 independent cases × 4 histories × 2 probes × 3 models. No controls were excluded.

| Model | Initial clean correct | Fresh retest clean correct | No answer line | Multiple answer lines | Length stop |
|---|---:|---:|---:|---:|---:|
| Gemma | 44 | 23 | 34 | 0 | 0 |
| Granite | 32 | 26 | 3 | 8 | 6 |
| Qwen | 36 | 27 | 32 | 0 | 0 |

The last three columns partition the malformed clean finals on retest. Of 180 clean final requests, 76 passed the full accuracy rule, 83 were malformed and 21 produced a parseable incorrect answer. All 180 separate clean input requests were correct. Different cases were used across trials, so the change cannot be attributed solely to the instruction.

The malformed category combines missing tags, multiple tags and truncated replies. Some replies contain a plausible final answer without the required tag. For instance, for a 250 mL bag and calculated rate of 5 mL/h, Qwen ended with two unlabelled numbers (5.0 and 50.0). This is a format failure despite the correct final number. Counting every format failure as an arithmetic mistake would be misleading. A parser change alone cannot eliminate Granite's six length stops. The contrast estimates in summary.txt are diagnostic only. They combine format compliance and calculation success and must not be used to claim that prior calculations improve performance.

Reproduce with `python -m ccp.evaluate trial`, `python -m ccp.evaluate repair` and `python analysis/check_gate.py` in the project environment. The last script independently counts raw termination reasons and tagged-line patterns, cross-checking the saved scores. The test suite also checks the planned main request count, which is not a collected sample size.

A further feasibility study would require a new protocol decision. A candidate is to restore the pilot's single final tag and explicit working instruction, keep intermediate extraction secondary, and benchmark format adherence and truncation on disjoint cases before any main collection. Do not tune against these same cases or relax the validity limits retrospectively.
