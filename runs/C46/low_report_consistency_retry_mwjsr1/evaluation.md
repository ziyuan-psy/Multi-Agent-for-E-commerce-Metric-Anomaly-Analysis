# C46 offline evaluation

Why did US revenue decline compared with last week? Is something wrong with the Facebook channel?

Original status: failed_checks. Structured gold: 9/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 6 |
| input_tokens | 46,485 |
| output_tokens | 3,753 |
| total_tokens | 50,238 |
| seconds | 41.68 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | False | False | True |
| baseline_8p_mean | 41619.68625000002 | 41619.68625 | True |
| comparison_period_value | 42195.43999999998 | 42195.44 | True |
| current_period_value | 41206.31000000001 | 41206.31 | True |
| root_cause_type | no_anomaly | no_anomaly | True |
| main_driver.dimension | None | None | True |
| main_driver.value | None | None | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
