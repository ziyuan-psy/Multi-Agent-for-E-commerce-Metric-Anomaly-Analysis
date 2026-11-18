# C51 offline evaluation

Why did China's order count fall so much compared with last week?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 4 |
| input_tokens | 35,252 |
| output_tokens | 1,073 |
| total_tokens | 36,325 |
| seconds | 15.33 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | orders | orders | True |
| anomaly_exists | False | False | True |
| baseline_8p_mean | 738.375 | 738.375 | True |
| comparison_period_value | 797 | 797 | True |
| current_period_value | 728 | 728 | True |
| root_cause_type | no_anomaly_calendar_effect | no_anomaly_calendar_effect | True |
| main_driver.dimension | None | None | True |
| main_driver.value | None | None | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
