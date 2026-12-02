# C12 offline evaluation

Brazil's revenue fell this week. Is it because conversion got worse?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 6 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.53 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | revenue | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 27004.90625 | None |
| comparison_period_value | None | 27319.89 | None |
| current_period_value | None | 23488.39 | None |
| root_cause_type | None | channel_traffic_drop | None |
| main_driver.dimension | None | traffic_source | None |
| main_driver.value | None | Facebook | None |
| hypothesis_check.verdict | None | rejected | None |

Runtime checks:
- ValueError: The fixed hypothesis rules do not cover the explicit user concern.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
