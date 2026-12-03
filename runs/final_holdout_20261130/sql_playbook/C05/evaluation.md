# C05 offline evaluation

Returns went up this week. Is Brazil behind the higher return rate?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 0 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.11 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | return_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.082226 | None |
| comparison_period_value | None | 0.078371 | None |
| current_period_value | None | 0.091605 | None |
| root_cause_type | None | category_return_spike | None |
| main_driver.dimension | None | category | None |
| main_driver.value | None | Outerwear & Coats | None |
| hypothesis_check.verdict | None | rejected | None |

Runtime checks:
- ValueError: The public question does not identify a supported dictionary metric.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
