# C22 offline evaluation

Why did the average order value in the US drop this week?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 51,068 |
| output_tokens | 4,212 |
| total_tokens | 55,280 |
| seconds | 31.87 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | aov | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 84.981518 | None |
| comparison_period_value | None | 85.071452 | None |
| current_period_value | None | 69.194693 | None |
| root_cause_type | None | aov_drop_basket_size | None |
| main_driver.dimension | None | revenue_decomposition | None |
| main_driver.value | None | units_per_order | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
