# C51 offline evaluation

Why did China's order count fall so much compared with last week?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 5 |
| input_tokens | 53,338 |
| output_tokens | 1,919 |
| total_tokens | 55,257 |
| seconds | 21.15 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | orders | None |
| anomaly_exists | None | False | None |
| baseline_8p_mean | None | 738.375 | None |
| comparison_period_value | None | 797 | None |
| current_period_value | None | 728 | None |
| root_cause_type | None | no_anomaly_calendar_effect | None |
| main_driver.dimension | None | None | None |
| main_driver.value | None | None | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
