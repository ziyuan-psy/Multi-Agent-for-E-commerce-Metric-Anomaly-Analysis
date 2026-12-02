# C05 offline evaluation

Returns went up this week. Is Brazil behind the higher return rate?

Original status: completed. Structured gold: 4/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 47,042 |
| output_tokens | 1,445 |
| total_tokens | 48,487 |
| seconds | 16.15 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | return_rate | return_rate | True |
| anomaly_exists | False | True | False |
| baseline_8p_mean | 0.08188006652431133 | 0.082226 | True |
| comparison_period_value | 0.07625272331154684 | 0.078371 | True |
| current_period_value | 0.08207343412526998 | 0.091605 | False |
| root_cause_type | no_anomaly | category_return_spike | False |
| main_driver.dimension | None | category | False |
| main_driver.value | None | Outerwear & Coats | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
