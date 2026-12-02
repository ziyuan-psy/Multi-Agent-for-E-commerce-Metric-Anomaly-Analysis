# C35 offline evaluation

Why did China's average delivery time increase this week?

Original status: failed_checks. Structured gold: N/A (no answer). Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 1 |
| model_calls | 5 |
| input_tokens | 28,208 |
| output_tokens | 2,931 |
| total_tokens | 31,139 |
| seconds | 22.52 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | None | avg_delivery_days | None |
| anomaly_exists | None | True | None |
| baseline_8p_mean | None | 4.001218 | None |
| comparison_period_value | None | 3.999612 | None |
| current_period_value | None | 4.396092 | None |
| root_cause_type | None | fulfillment_delay_dc | None |
| main_driver.dimension | None | distribution_center | None |
| main_driver.value | None | Mobile AL | None |
| hypothesis_check.verdict | None | None | None |

Runtime checks:
- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- Verifier: Missing tool to validate delivery-time hypothesis: please run get_shipping_times to obtain shipping/delivery metrics and confirm if fulfillment delays align with the observed increase.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
