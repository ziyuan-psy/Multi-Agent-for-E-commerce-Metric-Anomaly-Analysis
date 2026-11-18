# C23 offline evaluation

Total revenue dropped this week while orders held up. Did we cut prices?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.83 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 184217.05 | 184217.05 | True |
| comparison_period_value | 190945.27000000002 | 190945.27 | True |
| current_period_value | 159791.20000000033 | 159791.2 | True |
| root_cause_type | aov_drop_basket_size | aov_drop_basket_size | True |
| main_driver.dimension | revenue_decomposition | revenue_decomposition | True |
| main_driver.value | units_per_order | units_per_order | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
