# Initial post-pilot trial

All 1,440 assigned requests were recovered. After a Granite transport timeout, 464 responses for that model were retained and the remaining 16 requests were collected on restart. The client timeout increased from 300 to 1,800 seconds to allow slow decoding to reach the original 900-token calculation cap. No saved answers were replaced.

Clean final correctness was 36/60 for Qwen, 44/60 for Gemma and 32/60 for Granite. All missed the required 48. The prompt repair and independent retest are specified in protocol/CONFIRM.md. No confirmatory inference should use this trial.
