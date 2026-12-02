# C52 offline evaluation

China's revenue dropped sharply versus last week. What went wrong?

Original status: completed. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 4 |
| input_tokens | 36,681 |
| output_tokens | 1,660 |
| total_tokens | 38,341 |
| seconds | 18.25 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | False | False | True |
| baseline_8p_mean | 62682.32125000001 | 62682.32125 | True |
| comparison_period_value | 67689.88999999996 | 67689.89 | True |
| current_period_value | 61756.539999999986 | 61756.54 | True |
| root_cause_type | no_anomaly | no_anomaly_calendar_effect | False |
| main_driver.dimension | None | None | True |
| main_driver.value | None | None | True |
| hypothesis_check.verdict | supported | None | False |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
