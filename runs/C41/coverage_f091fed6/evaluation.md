# C41 offline evaluation

Why did the site-wide conversion rate drop this week? Did one channel's conversion get worse?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 7 |
| input_tokens | 72,092 |
| output_tokens | 3,492 |
| total_tokens | 75,584 |
| seconds | 151.03 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | conversion_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.283402 | None |
| comparison_period_value | None | 0.283715 | None |
| current_period_value | None | 0.23849 | None |
| root_cause_type | None | mix_shift | None |
| main_driver.dimension | None | session_source | None |
| main_driver.value | None | YouTube | None |
| hypothesis_check.verdict | None | rejected | None |

Runtime checks:
- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
