# Human review handoff

Status: failed_checks

Question: Why did the average order value in the US drop this week?

Target: aov; country: United States

Tool budget: 3/15

## Checked evidence

- Q2: run_sql
- Q3: get_revenue_decomposition

## Open issues

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- The provided results do not include a get_revenue_decomposition analysis, which is required to confirm whether the AOV drop was driven by units_per_order (basket size) vs. price or mix. Without decomposing revenue into orders, units_per_order, and avg_unit_price, we cannot validate the root_cause_type aov_drop_basket_size or confirm alignment with the eight-week baseline.

## Suggested follow-up queries

- get_revenue_decomposition

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
