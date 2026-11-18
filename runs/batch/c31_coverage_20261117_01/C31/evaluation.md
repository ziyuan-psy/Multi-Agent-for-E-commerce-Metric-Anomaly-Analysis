# C31 offline evaluation

Why did the average order shipping time increase this week?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 9 |
| input_tokens | 109,080 |
| output_tokens | 3,680 |
| total_tokens | 112,760 |
| seconds | 26.67 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | avg_ship_days | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 1.50064 | None |
| comparison_period_value | None | 1.501529 | None |
| current_period_value | None | 1.819957 | None |
| root_cause_type | None | fulfillment_delay_dc | None |
| main_driver.dimension | None | distribution_center | None |
| main_driver.value | None | Houston TX | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
