# Format or cases?

Diagnostic on cases that had already been used, clean data only, collected 30 December 2026 after both trials had failed and before the third design was frozen. Each of the three question formats was put to each of the three case sets (60 cases each). The matching cells come from the pilot and the two trials; the other 1,080 answers are new. All are scored with the current strict scorer. Nothing here enters a gate or the main study.

| Model | Cases | Question format | Correct | Wrong but readable | Malformed |
|---|---|---|---:|---:|---:|
| gemma-4-e4b | pilot | pilot | 58 | 2 | 0 |
| gemma-4-e4b | pilot | trial | 48 | 12 | 0 |
| gemma-4-e4b | pilot | repair | 21 | 3 | 36 |
| gemma-4-e4b | trial | pilot | 55 | 5 | 0 |
| gemma-4-e4b | trial | trial | 44 | 16 | 0 |
| gemma-4-e4b | trial | repair | 27 | 2 | 31 |
| gemma-4-e4b | repair | pilot | 57 | 3 | 0 |
| gemma-4-e4b | repair | trial | 45 | 15 | 0 |
| gemma-4-e4b | repair | repair | 23 | 3 | 34 |
| granite-4.2-8b | pilot | pilot | 51 | 6 | 3 |
| granite-4.2-8b | pilot | trial | 29 | 30 | 1 |
| granite-4.2-8b | pilot | repair | 30 | 21 | 9 |
| granite-4.2-8b | trial | pilot | 47 | 6 | 7 |
| granite-4.2-8b | trial | trial | 32 | 27 | 1 |
| granite-4.2-8b | trial | repair | 25 | 20 | 15 |
| granite-4.2-8b | repair | pilot | 50 | 7 | 3 |
| granite-4.2-8b | repair | trial | 33 | 25 | 2 |
| granite-4.2-8b | repair | repair | 26 | 17 | 17 |
| qwen3.5-9b | pilot | pilot | 60 | 0 | 0 |
| qwen3.5-9b | pilot | trial | 39 | 21 | 0 |
| qwen3.5-9b | pilot | repair | 32 | 0 | 28 |
| qwen3.5-9b | trial | pilot | 58 | 2 | 0 |
| qwen3.5-9b | trial | trial | 36 | 24 | 0 |
| qwen3.5-9b | trial | repair | 30 | 0 | 30 |
| qwen3.5-9b | repair | pilot | 58 | 2 | 0 |
| qwen3.5-9b | repair | trial | 35 | 25 | 0 |
| qwen3.5-9b | repair | repair | 27 | 1 | 32 |

**Reading.** The format explains the failures and the cases do not. Over 180 cases per format, correct answers with the pilot question were 170 (Gemma), 148 (Granite) and 176 (Qwen); with the first trial's format 137, 94 and 110; with the repaired format 71, 81 and 89. Within a format, the three case sets differ little. Granite with the pilot question was malformed or cut off in 13 of 180 answers (7.2%), above the 5% limit.

Reproduce: `PYTHONPATH=src:analysis python analysis/crossover.py table`
