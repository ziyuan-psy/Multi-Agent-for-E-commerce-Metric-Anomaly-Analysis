# C39 offline evaluation

Is the cancellation rate abnormal this week? If so, where is it coming from?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 4 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.38 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | cancel_rate | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 0.119905 | None |
| comparison_period_value | None | 0.119812 | None |
| current_period_value | None | 0.131922 | None |
| root_cause_type | None | country_cancel_spike | None |
| main_driver.dimension | None | country | None |
| main_driver.value | None | Japan | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
