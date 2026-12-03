# C09 offline evaluation

Total revenue grew strongly this week. Is China the reason?

Original status: completed. Structured gold: 6/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 3 |
| model_calls | 5 |
| input_tokens | 53,149 |
| output_tokens | 2,169 |
| total_tokens | 55,318 |
| seconds | 16.19 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 62682.32125000001 | 184217.05 | False |
| comparison_period_value | 67689.88999999996 | 190945.27 | False |
| current_period_value | 67862.05999999997 | 202827.04 | False |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | True |
| main_driver.dimension | traffic_source | traffic_source | True |
| main_driver.value | Display | Display | True |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
