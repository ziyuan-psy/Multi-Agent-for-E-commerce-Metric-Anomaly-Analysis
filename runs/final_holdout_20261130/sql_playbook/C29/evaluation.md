# C29 offline evaluation

Why did US revenue fall this week?

Original status: completed. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.76 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000002 | 41619.68625 | True |
| comparison_period_value | 42195.43999999998 | 42195.44 | True |
| current_period_value | 38007.15000000004 | 38007.15 | True |
| root_cause_type | price_drop | price_drop | True |
| main_driver.dimension | revenue_decomposition | category | False |
| main_driver.value | avg_unit_price | Outerwear & Coats | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
