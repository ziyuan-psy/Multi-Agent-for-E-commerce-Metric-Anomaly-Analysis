# C31 offline evaluation

Why did the average order shipping time increase this week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 4 |
| input_tokens | 38,178 |
| output_tokens | 1,983 |
| total_tokens | 40,161 |
| seconds | 35.79 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | avg_ship_days | avg_ship_days | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 1.5006404684774588 | 1.50064 | True |
| comparison_period_value | 1.5015285884272114 | 1.501529 | True |
| current_period_value | 1.819956625852632 | 1.819957 | True |
| root_cause_type | fulfillment_delay_dc | fulfillment_delay_dc | True |
| main_driver.dimension | distribution_center | distribution_center | True |
| main_driver.value | Houston TX | Houston TX | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
