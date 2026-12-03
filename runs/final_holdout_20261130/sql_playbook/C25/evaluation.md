# C25 offline evaluation

What explains the decline in Brazil's revenue this week?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.53 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | revenue | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 27004.90625 | None |
| comparison_period_value | None | 27319.89 | None |
| current_period_value | None | 23154.01 | None |
| root_cause_type | None | aov_drop_basket_size | None |
| main_driver.dimension | None | revenue_decomposition | None |
| main_driver.value | None | units_per_order | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
