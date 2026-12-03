# C33 offline evaluation

Why are US orders taking longer to ship this week?

Original status: completed. Structured gold: 1/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 3 |
| input_tokens | 24,866 |
| output_tokens | 656 |
| total_tokens | 25,522 |
| seconds | 6.43 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | orders | avg_ship_days | False |
| anomaly_exists | False | True | False |
| baseline_8p_mean | 489.75 | 1.501836 | False |
| comparison_period_value | 496 | 1.501418 | False |
| current_period_value | 488 | 1.7583 | False |
| root_cause_type | no_anomaly | fulfillment_delay_dc | False |
| main_driver.dimension | None | distribution_center | False |
| main_driver.value | None | Chicago IL | False |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
