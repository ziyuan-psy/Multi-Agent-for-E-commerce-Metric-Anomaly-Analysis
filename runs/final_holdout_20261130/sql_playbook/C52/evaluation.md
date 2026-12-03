# C52 offline evaluation

China's revenue dropped sharply versus last week. What went wrong?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.57 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | revenue | None |
| anomaly_exists | None | False | None |
| baseline_8p_mean | None | 62682.32125 | None |
| comparison_period_value | None | 67689.89 | None |
| current_period_value | None | 61756.54 | None |
| root_cause_type | None | no_anomaly_calendar_effect | None |
| main_driver.dimension | None | None | None |
| main_driver.value | None | None | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
