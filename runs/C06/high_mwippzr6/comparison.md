# C06 reasoning effort comparison

| Measure | low | high |
| --- | --- | --- |
| Original runtime status | failed_checks | stopped |
| Prediction produced | True | True |
| Structured gold fields passed | 9/9 | 8/9 |
| Current-validator errors | 0 | 3 |
| tool_calls | 8 | 3 |
| model_calls | 11 | 5 |
| input_tokens | 92,089 | 22,324 |
| output_tokens | 9,468 | 39,716 |
| total_tokens | 101,557 | 62,040 |
| seconds | 67.99 | 300.09 |
| SQL successes / errors | 5 / 2 | 3 / 0 |

## Field checks

| Field | Gold | low | high |
| --- | --- | --- | --- |
| metric | revenue | revenue | revenue |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 27004.90625 | 27004.906250000065 | 27004.906250000065 |
| comparison_period_value | 27319.89 | 27319.890000000065 | 27319.89 |
| current_period_value | 32069.52 | 32069.52000000012 | 32069.52000000012 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | mix_shift |
| main_driver.dimension | traffic_source | traffic_source | traffic_source |
| main_driver.value | Facebook | Facebook | Facebook |
| hypothesis_check.verdict | rejected | rejected | rejected |

## Limits and interpretation

Historical low run predates the purchases/purchase_sessions alias fix and passed offline revalidation; its measured cost includes the old validator's extra revision. These are two individual runs, not a controlled same-version A/B or a stability estimate.

Nine structured gold fields and actual query checks; no full narrative score.

Usage totals cover returned model responses. An interrupted in-flight request may have no reported usage.

High stop/check details:
- TimeoutError: 

Gold is read only by this post-run comparison, not by the solving Agent.
