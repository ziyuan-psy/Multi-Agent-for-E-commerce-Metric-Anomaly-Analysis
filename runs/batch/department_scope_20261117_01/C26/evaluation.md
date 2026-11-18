# C26 offline evaluation

Why did menswear (Men) revenue decline compared with last week?

Original status: completed. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 48,805 |
| output_tokens | 2,062 |
| total_tokens | 50,867 |
| seconds | 19.4 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 97027.50374999981 | 97027.50375 | True |
| comparison_period_value | 98638.65999999979 | 98638.66 | True |
| current_period_value | 88585.87999999983 | 88585.88 | True |
| root_cause_type | price_drop | price_drop | True |
| main_driver.dimension | revenue_decomposition | category | False |
| main_driver.value | avg_unit_price | Outerwear & Coats | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
