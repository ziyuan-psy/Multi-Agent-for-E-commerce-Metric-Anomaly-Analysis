# C49 offline evaluation

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Original status: completed. Structured gold: 1/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 6 |
| input_tokens | 63,606 |
| output_tokens | 2,068 |
| total_tokens | 65,674 |
| seconds | 16.14 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | return_rate | return_rate | True |
| anomaly_exists | True | False | False |
| baseline_8p_mean | 0.1014697626539732 | 0.082226 | False |
| comparison_period_value | 0.08571428571428572 | 0.078371 | False |
| current_period_value | 0.3333333333333333 | 0.084583 | False |
| root_cause_type | category_return_spike | no_anomaly | False |
| main_driver.dimension | category | None | False |
| main_driver.value | Shorts | None | False |
| hypothesis_check.verdict | supported | None | False |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
