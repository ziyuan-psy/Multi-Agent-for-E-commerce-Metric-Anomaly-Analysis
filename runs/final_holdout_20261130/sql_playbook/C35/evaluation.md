# C35 offline evaluation

Why did China's average delivery time increase this week?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.19 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | avg_delivery_days | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 4.001218 | None |
| comparison_period_value | None | 3.999612 | None |
| current_period_value | None | 4.396092 | None |
| root_cause_type | None | fulfillment_delay_dc | None |
| main_driver.dimension | None | distribution_center | None |
| main_driver.value | None | Mobile AL | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: Fixed attribution is not implemented for metric 'avg_delivery_days'.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
