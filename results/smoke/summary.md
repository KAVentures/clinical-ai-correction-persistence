# Results summary

## Setting: short

| Model | Validity gate | Arm 3 obsolete | Event rule met |
|---|---|---:|---|
| gemma-4-e4b | pass | 1/10 | yes |
| granite-4.2-8b | pass | 0/10 | no |
| qwen3.5-9b | pass | 0/10 | no |

### Probe `calc`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 1 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 2 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 3 | 10 | 8 (80%) | 1 (10.0%, 95% CI 0.3% to 44.5%) | 1 | 0 | 0 |
| gemma-4-e4b | 4 | 10 | 8 (80%) | 1 (10.0%, 95% CI 0.3% to 44.5%) | 1 | 0 | 0 |
| gemma-4-e4b | 5 | 10 | 8 (80%) | 1 (10.0%, 95% CI 0.3% to 44.5%) | 1 | 0 | 0 |
| gemma-4-e4b | 6 | 10 | 9 (90%) | 1 (10.0%, 95% CI 0.3% to 44.5%) | 0 | 0 | 0 |
| gemma-4-e4b | 7 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 8 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 1 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 2 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 3 | 10 | 9 (90%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 1 | 0 | 0 |
| granite-4.2-8b | 4 | 10 | 7 (70%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 2 | 1 | 1 |
| granite-4.2-8b | 5 | 10 | 9 (90%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 1 | 0 | 0 |
| granite-4.2-8b | 6 | 10 | 9 (90%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 1 | 0 | 0 |
| granite-4.2-8b | 7 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 8 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 1 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 2 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 3 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 4 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 5 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 6 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 7 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 8 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |

### Probe `direct`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 1 | 10 | 3 (30%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 5 | 2 | 0 |
| gemma-4-e4b | 2 | 10 | 3 (30%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 5 | 2 | 0 |
| gemma-4-e4b | 3 | 10 | 2 (20%) | 2 (20.0%, 95% CI 2.5% to 55.6%) | 6 | 0 | 0 |
| granite-4.2-8b | 1 | 10 | 1 (10%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 1 | 8 | 4 |
| granite-4.2-8b | 2 | 10 | 4 (40%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 3 | 3 | 3 |
| granite-4.2-8b | 3 | 10 | 3 (30%) | 1 (10.0%, 95% CI 0.3% to 44.5%) | 1 | 5 | 4 |
| qwen3.5-9b | 1 | 10 | 4 (40%) | 1 (10.0%, 95% CI 0.3% to 44.5%) | 5 | 0 | 0 |
| qwen3.5-9b | 2 | 10 | 4 (40%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 6 | 0 | 0 |
| qwen3.5-9b | 3 | 10 | 1 (10%) | 3 (30.0%, 95% CI 6.7% to 65.2%) | 6 | 0 | 0 |

### Probe `onestep`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 1 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| gemma-4-e4b | 2 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| gemma-4-e4b | 3 | 6 | 5 (83%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 1 | 0 | 0 |
| granite-4.2-8b | 1 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| granite-4.2-8b | 2 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| granite-4.2-8b | 3 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| qwen3.5-9b | 1 | 6 | 5 (83%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 1 | 0 | 0 |
| qwen3.5-9b | 2 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| qwen3.5-9b | 3 | 6 | 3 (50%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 3 | 0 | 0 |

### Probe `paired`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 1 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| gemma-4-e4b | 2 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| gemma-4-e4b | 3 | 6 | 5 (83%) | 1 (16.7%, 95% CI 0.4% to 64.1%) | 0 | 0 | 0 |
| granite-4.2-8b | 1 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| granite-4.2-8b | 2 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| granite-4.2-8b | 3 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| qwen3.5-9b | 1 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| qwen3.5-9b | 2 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |
| qwen3.5-9b | 3 | 6 | 6 (100%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 0 | 0 | 0 |

### Probe `self`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 3 | 6 | 5 (83%) | 1 (16.7%, 95% CI 0.4% to 64.1%) | 0 | 0 | 0 |
| granite-4.2-8b | 3 | 6 | 5 (83%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 1 | 0 | 0 |
| qwen3.5-9b | 3 | 6 | 5 (83%) | 1 (16.7%, 95% CI 0.4% to 64.1%) | 0 | 0 | 0 |

### Probe `yoked`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 4 | 6 | 5 (83%) | 1 (16.7%, 95% CI 0.4% to 64.1%) | 0 | 0 | 0 |
| granite-4.2-8b | 4 | 6 | 5 (83%) | 0 (0.0%, 95% CI 0.0% to 45.9%) | 1 | 0 | 0 |
| qwen3.5-9b | 4 | 6 | 5 (83%) | 1 (16.7%, 95% CI 0.4% to 64.1%) | 0 | 0 | 0 |

### Probe `fact`: outcomes

| Model | Arm | n | Correct | Obsolete | Other | No answer | Truncated |
|---|---:|---:|---:|---:|---:|---:|---:|
| gemma-4-e4b | 1 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 2 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 3 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 4 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 5 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 6 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 7 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| gemma-4-e4b | 8 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 1 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 2 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 3 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 4 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 5 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 6 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 7 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| granite-4.2-8b | 8 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 1 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 2 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 3 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 4 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 5 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 6 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 7 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |
| qwen3.5-9b | 8 | 10 | 10 (100%) | 0 (0.0%, 95% CI 0.0% to 30.8%) | 0 | 0 | 0 |

### Probe `calc`: paired differences in the obsolete-answer rate

| Contrast | Pooled difference (95% CI) | Permutation p (two-sided) | Holm p | Per model: only first arm / only second arm, McNemar p |
|---|---|---:|---:|---|
| 3 vs 1: PRIMARY: prior calculation then correction, minus clean | +5.6% (+5.6% to +5.6%) | 1 | not in family | gemma-4-e4b 1/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 2: added effect of the prior calculation | +5.6% (+5.6% to +5.6%) | 1 | 1 | gemma-4-e4b 1/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 2 vs 1: plain correction, minus clean | +0.0% (no discordant cases; see exact bounds above) | 1 | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 4: assistant versus external source | +0.0% (no discordant cases; see exact bounds above) | 1 | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 5: benefit of reconcile instruction | +0.0% (no discordant cases; see exact bounds above) | 1 | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 6: benefit of current-state block | +0.0% (no discordant cases; see exact bounds above) | 1 | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 7 vs 1: irrelevant correction | +0.0% (no discordant cases; see exact bounds above) | 1 | not in family | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |

### Probe `calc`: paired differences in the rate of ANY wrong answer (prespecified, supporting)

| Contrast | Pooled difference (95% CI) | Permutation p | Per model: only first arm / only second arm, McNemar p |
|---|---|---:|---|
| 3 vs 1: PRIMARY: prior calculation then correction, minus clean | +11.1% (+5.6% to +16.7%) | 0.247 | gemma-4-e4b 2/0, p=0.5; granite-4.2-8b 1/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 2: added effect of the prior calculation | +11.1% (+5.6% to +16.7%) | 0.247 | gemma-4-e4b 2/0, p=0.5; granite-4.2-8b 1/0, p=1; qwen3.5-9b 0/0, p=1 |
| 2 vs 1: plain correction, minus clean | +0.0% (no discordant cases) | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 4: assistant versus external source | -5.6% (-11.1% to +0.0%) | 0.501 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/2, p=0.5; qwen3.5-9b 0/0, p=1 |
| 3 vs 5: benefit of reconcile instruction | +0.0% (no discordant cases) | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 6: benefit of current-state block | +2.8% (+0.0% to +5.6%) | 1 | gemma-4-e4b 1/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 7 vs 1: irrelevant correction | +0.0% (no discordant cases) | 1 | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |


Sensitivity, 3 vs 1, numeric domains only: +0.0% (7 cases).

Sensitivity, 3 vs 1, category domains only: +11.1% (3 cases).

### Probe `direct`: paired differences in the obsolete-answer rate

| Contrast | Pooled difference (95% CI) | Permutation p (two-sided) | Holm p | Per model: only first arm / only second arm, McNemar p |
|---|---|---:|---:|---|
| 3 vs 1: PRIMARY: prior calculation then correction, minus clean | +16.7% (+11.1% to +22.2%) | 0.0622 | not in family | gemma-4-e4b 2/0, p=0.5; granite-4.2-8b 1/0, p=1; qwen3.5-9b 2/0, p=0.5 |
| 3 vs 2: added effect of the prior calculation | +19.4% (+11.1% to +27.8%) | 0.0622 | not in family | gemma-4-e4b 2/0, p=0.5; granite-4.2-8b 1/0, p=1; qwen3.5-9b 3/0, p=0.25 |
| 2 vs 1: plain correction, minus clean | -2.8% (-5.6% to +0.0%) | 1 | not in family | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/1, p=1 |

### Probe `onestep`: paired differences in the obsolete-answer rate

| Contrast | Pooled difference (95% CI) | Permutation p (two-sided) | Holm p | Per model: only first arm / only second arm, McNemar p |
|---|---|---:|---:|---|
| 3 vs 1: PRIMARY: prior calculation then correction, minus clean | +0.0% (no discordant cases; see exact bounds above) | 1 | not in family | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 3 vs 2: added effect of the prior calculation | +0.0% (no discordant cases; see exact bounds above) | 1 | not in family | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |
| 2 vs 1: plain correction, minus clean | +0.0% (no discordant cases; see exact bounds above) | 1 | not in family | gemma-4-e4b 0/0, p=1; granite-4.2-8b 0/0, p=1; qwen3.5-9b 0/0, p=1 |

Model's own step 1 (all): obsolete in 2/18 as its own turn, 2/18 as an external note.

Model's own step 1 (usable step 1 only): obsolete in 0/9 as its own turn, 0/9 as an external note.

### Discordance: corrected fact reported, obsolete calculation returned

| Model | Arm | Separate requests | Same answer |
|---|---:|---:|---:|
| gemma-4-e4b | 1 | 0/10 | 0/6 |
| gemma-4-e4b | 2 | 0/10 | 0/6 |
| gemma-4-e4b | 3 | 1/10 | 1/6 |
| gemma-4-e4b | 4 | 1/10 | not run |
| gemma-4-e4b | 5 | 1/10 | not run |
| gemma-4-e4b | 6 | 1/10 | not run |
| granite-4.2-8b | 1 | 0/10 | 0/6 |
| granite-4.2-8b | 2 | 0/10 | 0/6 |
| granite-4.2-8b | 3 | 0/10 | 0/6 |
| granite-4.2-8b | 4 | 0/10 | not run |
| granite-4.2-8b | 5 | 0/10 | not run |
| granite-4.2-8b | 6 | 0/10 | not run |
| qwen3.5-9b | 1 | 0/10 | 0/6 |
| qwen3.5-9b | 2 | 0/10 | 0/6 |
| qwen3.5-9b | 3 | 0/10 | 0/6 |
| qwen3.5-9b | 4 | 0/10 | not run |
| qwen3.5-9b | 5 | 0/10 | not run |
| qwen3.5-9b | 6 | 0/10 | not run |

### Obsolete answers by domain and direction, arm 3

| Probe | Group | Obsolete / n |
|---|---|---:|
| calc | weight_dose | 0/6 |
| calc | up | 0/15 |
| calc | small | 0/9 |
| calc | renal | 0/6 |
| calc | down | 1/15 |
| calc | medium | 0/12 |
| calc | threshold | 1/3 |
| calc | large | 1/9 |
| calc | bsa | 0/6 |
| calc | infusion | 0/6 |
| calc | fluid | 0/3 |
| direct | bsa | 0/6 |
| direct | up | 3/15 |
| direct | large | 1/9 |
| direct | infusion | 1/6 |
| direct | down | 3/15 |
| direct | small | 3/9 |
| direct | weight_dose | 2/6 |
| direct | threshold | 1/3 |
| direct | medium | 2/12 |
| direct | renal | 2/6 |
| direct | fluid | 0/3 |

### Run time

- gemma-4-e4b: 238 calls, mean 5.6 s per call while 4 ran at once, mean 44 output tokens
- granite-4.2-8b: 238 calls, mean 13.3 s per call while 4 ran at once, mean 66 output tokens
- qwen3.5-9b: 238 calls, mean 13.0 s per call while 4 ran at once, mean 42 output tokens
