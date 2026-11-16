# C46 offline evaluation

Why did US revenue decline compared with last week? Is something wrong with the Facebook channel?

Original status: failed_checks. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 9 |
| input_tokens | 98,347 |
| output_tokens | 5,034 |
| total_tokens | 103,381 |
| seconds | 46.18 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | False | False | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 41206.31000000005 | 41206.31 | True |
| root_cause_type | mix_shift | no_anomaly | False |
| main_driver.dimension | traffic_source | None | False |
| main_driver.value | Search | None | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- mix_shift in this task concerns ratio denominator weights; investigate the mechanism of the additive metric instead.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
