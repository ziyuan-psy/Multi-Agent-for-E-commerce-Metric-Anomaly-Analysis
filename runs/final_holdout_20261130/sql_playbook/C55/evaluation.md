# C55 offline evaluation

Units sold in China fell versus last week. Is Chinese demand slumping?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 2 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.22 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | units | None |
| anomaly_exists | None | False | None |
| baseline_8p_mean | None | 1071.5 | None |
| comparison_period_value | None | 1158 | None |
| current_period_value | None | 1045 | None |
| root_cause_type | None | no_anomaly_calendar_effect | None |
| main_driver.dimension | None | None | None |
| main_driver.value | None | None | None |
| hypothesis_check.verdict | None | rejected | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
