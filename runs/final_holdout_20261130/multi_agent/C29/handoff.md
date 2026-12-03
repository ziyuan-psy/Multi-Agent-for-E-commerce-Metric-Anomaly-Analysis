# Human review handoff

Status: failed_checks

Question: Why did US revenue fall this week?

Target: revenue; country: United States

Tool budget: 5/15

## Checked evidence

- Q2: get_revenue; overall anomaly flag = True
- Q3: run_sql
- Q4: get_sessions
- Q5: get_revenue_decomposition

## Open issues

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Missing get_revenue_decomposition tool results needed to confirm the mechanism (orders, units_per_order, avg_unit_price) behind the revenue drop.

## Suggested follow-up queries

- get_revenue_decomposition

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
