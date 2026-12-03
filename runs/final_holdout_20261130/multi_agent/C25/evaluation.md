# C25 offline evaluation

What explains the decline in Brazil's revenue this week?

Original status: completed. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 53,248 |
| output_tokens | 2,673 |
| total_tokens | 55,921 |
| seconds | 20.5 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 27004.906249999978 | 27004.90625 | True |
| comparison_period_value | 27319.889999999985 | 27319.89 | True |
| current_period_value | 23154.00999999998 | 23154.01 | True |
| root_cause_type | aov_drop_basket_size | aov_drop_basket_size | True |
| main_driver.dimension | revenue_decomposition | revenue_decomposition | True |
| main_driver.value | units_per_order | units_per_order | True |
| hypothesis_check.verdict | supported | None | False |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
