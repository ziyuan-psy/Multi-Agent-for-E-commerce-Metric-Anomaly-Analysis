# C46 offline evaluation

Why did US revenue decline compared with last week? Is something wrong with the Facebook channel?

Original status: completed. Structured gold: 9/9. Acceptance passed: True.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 52,769 |
| output_tokens | 2,021 |
| total_tokens | 54,790 |
| seconds | 27.67 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | False | False | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 41206.31000000005 | 41206.31 | True |
| root_cause_type | no_anomaly | no_anomaly | True |
| main_driver.dimension | None | None | True |
| main_driver.value | None | None | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
