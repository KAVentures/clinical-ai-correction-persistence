# Why change the feasibility test?

Run `python analysis/diagnose.py > analysis/failures.csv` to trace all 534 failed calculations across both trials to raw responses. Each trial had 720 calculations. This is a deterministic audit, not human adjudication.

The first trial had 215 parseable errors and three format failures. Of the 215, 184 also missed the intermediate target. Conversely 88 correct finals had incorrect intermediates. Category boundaries and scoring tolerances can conceal intermediate errors. Even a match to the unused candidate on clean data is classified as obsolete by the diagnostic scorer. That label does not demonstrate reliance.

The second trial had 97 parseable errors and 219 format failures, including 189 missing tags, 15 repeated tags and 15 length stops. A readable final number without a tag fails the contractual metric. More explicit instructions did not ensure machine readability. Changing the cases prevents a causal comparison of prompting styles. Preserve strict scoring, restore the pilot question verbatim, and avoid requiring structured intermediate reporting. Intermediate accuracy is unavailable without an explicit tag. Treat unstructured working as exploratory only.
