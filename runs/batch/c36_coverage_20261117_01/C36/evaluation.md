# C36 offline evaluation

Why did the order cancellation rate rise this week?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 5 |
| input_tokens | 53,609 |
| output_tokens | 2,442 |
| total_tokens | 56,051 |
| seconds | 19.3 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | cancel_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.119905 | None |
| comparison_period_value | None | 0.119812 | None |
| current_period_value | None | 0.140472 | None |
| root_cause_type | None | country_cancel_spike | None |
| main_driver.dimension | None | country | None |
| main_driver.value | None | South Korea | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
