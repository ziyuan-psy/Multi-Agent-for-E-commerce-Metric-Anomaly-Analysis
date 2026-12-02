# C49 offline evaluation

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.3 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | return_rate | None |
| anomaly_exists | None | False | None |
| baseline_8p_mean | None | 0.082226 | None |
| comparison_period_value | None | 0.078371 | None |
| current_period_value | None | 0.084583 | None |
| root_cause_type | None | no_anomaly | None |
| main_driver.dimension | None | None | None |
| main_driver.value | None | None | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
