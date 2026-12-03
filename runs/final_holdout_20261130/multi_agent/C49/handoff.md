# Human review handoff

Status: failed_checks

Question: Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Target: return_rate; country: Belgium

Tool budget: 4/15

## Checked evidence

- Q2: get_return_rates; overall anomaly flag = True
- Q3: get_return_rates
- Q4: get_return_rates

## Open issues

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Country mix_shift contradicts the observed country rate/mix effects: own-rate changes exceed denominator-weight changes.

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
