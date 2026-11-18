# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 8/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 96,831 |
| output_tokens | 3,154 |
| total_tokens | 99,985 |
| seconds | 37.65 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | funnel_conversion_drop | funnel_conversion_drop | True |
| main_driver.dimension | browser | browser | True |
| main_driver.value | Chrome | Chrome | True |
| hypothesis_check.verdict | supported | rejected | False |

Runtime checks:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
