# Supplemental C01 gold comparison

Supplemental offline comparison using the tolerance supplied by gold; not an official evaluator success.

Original status: completed. Gold: 1/9. Acceptance: failed.

Numeric tolerance: {'absolute': 0.005}. Production evaluator stopped on missing relative tolerance; no code or original result was changed.

| Field | Actual | Gold | Passed |
| --- | --- | --- | --- |
| metric | revenue | return_rate | False |
| anomaly_exists | False | True | False |
| baseline_8p_mean | 41619.68625000006 | 0.082226 | False |
| comparison_period_value | 42195.440000000046 | 0.078371 | False |
| current_period_value | 41544.52000000005 | 0.108841 | False |
| root_cause_type | no_anomaly | category_return_spike | False |
| main_driver.dimension | None | category | False |
| main_driver.value | None | Jeans | False |
| hypothesis_check.verdict | not_applicable | None | True |
