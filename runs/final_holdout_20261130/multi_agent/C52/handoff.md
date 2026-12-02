# Human review handoff

Status: failed_checks

Question: China's revenue dropped sharply versus last week. What went wrong?

Target: revenue; country: China

Tool budget: 3/15

## Checked evidence

- Q2: get_revenue; overall anomaly flag = False
- Q3: get_revenue_decomposition

## Draft hypotheses (unverified)

- What went wrong? → supported (draft 1)
- What went wrong? → supported (draft 2)

## Open issues

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Missing get_revenue_decomposition tool results to support the claimed mechanism. Need orders, units_per_order, and avg_unit_price to explain revenue decline across channels.

## Suggested follow-up queries

- get_revenue_decomposition

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
