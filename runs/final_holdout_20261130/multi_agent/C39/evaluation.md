# C39 offline evaluation

Is the cancellation rate abnormal this week? If so, where is it coming from?

Original status: failed_checks. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 7 |
| input_tokens | 55,317 |
| output_tokens | 1,819 |
| total_tokens | 57,136 |
| seconds | 19.97 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | cancel_rate | cancel_rate | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 0.11990495938878162 | 0.119905 | True |
| comparison_period_value | 0.11981205951448708 | 0.119812 | True |
| current_period_value | 0.13192182410423453 | 0.131922 | True |
| root_cause_type | mix_shift | country_cancel_spike | False |
| main_driver.dimension | country | country | True |
| main_driver.value | Japan | Japan | True |
| hypothesis_check.verdict | not_applicable | None | True |

Runtime checks:
- The observed country's own cancellation-rate increase dominates its mix effect; use country_cancel_spike with the observed country.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
