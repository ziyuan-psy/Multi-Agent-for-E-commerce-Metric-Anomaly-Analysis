# C18 offline evaluation

US revenue is down this week. Did we lose traffic?

Original status: failed_checks. Structured gold: 7/9. Acceptance passed: False.

| Measure | Value |
| --- | ---: |
| tool_calls | 5 |
| model_calls | 8 |
| input_tokens | 93,776 |
| output_tokens | 3,087 |
| total_tokens | 96,863 |
| seconds | 42.59 |

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | revenue | True |
| anomaly_exists | True | True | True |
| baseline_8p_mean | 41619.68625000006 | 41619.68625 | True |
| comparison_period_value | 42195.440000000046 | 42195.44 | True |
| current_period_value | 37457.83000000002 | 37457.83 | True |
| root_cause_type | funnel_conversion_drop | funnel_conversion_drop | True |
| main_driver.dimension | conversion_rate | browser | False |
| main_driver.value | decreased | Chrome | False |
| hypothesis_check.verdict | rejected | rejected | True |

Runtime checks:
- Leave calendar statements to the code-generated country/time check; remove them from model prose.
- main_driver.dimension must use a dictionary dimension identifier.
- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.

Structured gold fields and saved query checks; not a full narrative score.

Reported usage covers returned responses; a failed/in-flight request may have unknown usage.

Gold was read only by this post-run evaluator, not by the solving Agent.
