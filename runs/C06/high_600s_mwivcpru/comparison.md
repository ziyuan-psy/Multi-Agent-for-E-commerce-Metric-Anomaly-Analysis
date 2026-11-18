# C06 reasoning effort comparison

| Measure | low | high |
| --- | --- | --- |
| Original runtime status | failed_checks | stopped |
| Prediction produced | True | False |
| Structured gold fields passed | 9/9 | N/A (no answer) |
| Current-validator errors | 0 | N/A |
| tool_calls | 8 | 1 |
| model_calls | 11 | 2 |
| input_tokens | 92,089 | 4,104 |
| output_tokens | 9,468 | 13,461 |
| total_tokens | 101,557 | 17,565 |
| seconds | 67.99 | 155.87 |
| SQL successes / errors | 5 / 2 | 0 / 0 |

## Field checks

| Field | Gold | low | high |
| --- | --- | --- | --- |
| metric | revenue | revenue | None |
| anomaly_exists | True | True | None |
| baseline_8p_mean | 27004.90625 | 27004.906250000065 | None |
| comparison_period_value | 27319.89 | 27319.890000000065 | None |
| current_period_value | 32069.52 | 32069.52000000012 | None |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | None |
| main_driver.dimension | traffic_source | traffic_source | None |
| main_driver.value | Facebook | Facebook | None |
| hypothesis_check.verdict | rejected | rejected | None |

## Limits and interpretation

Historical low run predates the purchases/purchase_sessions alias fix and passed offline revalidation; its measured cost includes the old validator's extra revision. These are two individual runs, not a controlled same-version A/B or a stability estimate.

Nine structured gold fields and actual query checks; no full narrative score.

Usage totals cover returned model responses. An interrupted in-flight request may have no reported usage.

High stop/check details:
- InternalServerError: litellm.InternalServerError: InternalServerError: OpenAIException - Internal Server Error

Gold is read only by this post-run comparison, not by the solving Agent.
