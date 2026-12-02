# C19 offline evaluation

Why did Brazil's order count fall this week?

Original status: stopped. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 0 |
| input_tokens | 0 |
| output_tokens | 0 |
| total_tokens | 0 |
| seconds | 0.25 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | orders | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 317.75 | None |
| comparison_period_value | None | 322 | None |
| current_period_value | None | 282 | None |
| root_cause_type | None | funnel_conversion_drop | None |
| main_driver.dimension | None | browser | None |
| main_driver.value | None | Safari | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- ValueError: Anomalous order-count attribution is outside this minimal playbook.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
