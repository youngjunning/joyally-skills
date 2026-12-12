# Report contract

Lead with the result the reader can act on, not a score.

## Required evidence block

- Target and user task
- Mode: field, navigation, user flow, long session or release gate
- Build and environment identity
- Cache/auth/service-worker state
- Run count and statistic used
- Data sources and collection time
- Known validity warnings

## Findings

For each finding include:

1. user-visible symptom;
2. measured evidence and context;
3. supported cause and confidence;
4. counter-test and result;
5. owner and smallest useful change;
6. expected metric movement and risk;
7. verification and rollback signal.

Separate facts, inference and hypotheses. Do not use “critical” merely because a generic threshold is poor; severity also depends on affected users and task importance.

## Comparison table

For before/after or candidate/baseline work, include compatible values only:

| Metric | Baseline median / p75 | Candidate median / p75 | Delta | Range | Budget | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |

State “inconclusive” when the experiment contract differs, sample size is insufficient, or variance prevents the claimed direction. Do not silently discard failed or slow runs.

## Boundaries

Distinguish:

- measured locally vs observed in the field;
- diagnosed vs fixed;
- fixed in source vs built/deployed;
- deployed vs verified by real users.

List missing evidence only when it changes the decision. End with the next owned action and the observable condition that closes it.
