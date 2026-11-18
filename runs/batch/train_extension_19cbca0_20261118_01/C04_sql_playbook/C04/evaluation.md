# C04 offline evaluation

The US return rate looks high this week. What is causing it?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.43 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | return_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.081703 | None |
| comparison_period_value | None | 0.073611 | None |
| current_period_value | None | 0.105042 | None |
| root_cause_type | None | category_return_spike | None |
| main_driver.dimension | None | category | None |
| main_driver.value | None | Sweaters | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
