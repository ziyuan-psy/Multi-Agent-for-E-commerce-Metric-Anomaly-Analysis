# C11 offline evaluation

Why did US revenue drop sharply compared with last week?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 64,867 |
| output_tokens | 2,301 |
| total_tokens | 67,168 |
| seconds | 31.57 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | revenue | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 41619.68625 | None |
| comparison_period_value | None | 42195.44 | None |
| current_period_value | None | 31027.98 | None |
| root_cause_type | None | channel_traffic_drop | None |
| main_driver.dimension | None | traffic_source | None |
| main_driver.value | None | Search | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- Invalid final JSON: Query overall current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
