# C21 offline evaluation

Why did Germany's revenue fall this week even though the order count looks about the same?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 80,903 |
| output_tokens | 2,428 |
| total_tokens | 83,331 |
| seconds | 29.47 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 7656.364999999997 | 7656.365 | True |
| comparison_period_value | 7755.0599999999995 | 7755.06 | True |
| current_period_value | 6154.989999999999 | 6154.99 | True |
| root_cause_type | aov_drop_basket_size | aov_drop_basket_size | True |
| main_driver.dimension | revenue_decomposition | revenue_decomposition | True |
| main_driver.value | units_per_order | units_per_order | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
