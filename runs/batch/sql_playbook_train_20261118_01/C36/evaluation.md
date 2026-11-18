# C36 offline evaluation

Why did the order cancellation rate rise this week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.35 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | cancel_rate | cancel_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.11990495938878164 | 0.119905 | True |
| comparison_period_value | 0.11981205951448708 | 0.119812 | True |
| current_period_value | 0.14047231270358307 | 0.140472 | True |
| root_cause_type | country_cancel_spike | country_cancel_spike | True |
| main_driver.dimension | country | country | True |
| main_driver.value | South Korea | South Korea | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
