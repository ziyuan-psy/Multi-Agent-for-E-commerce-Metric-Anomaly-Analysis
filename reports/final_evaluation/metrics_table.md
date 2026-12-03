# Content diagnostics — post-run scoring

Includes saved unpublished drafts; does not mean successful delivery. Original tolerances and gold labels are unchanged. Hypothesis verdict is scored on five applicable cases only.

| Content metric (no delivery gate) | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Saved diagnostic objects | 4/17 (23.5%) | 17/17 (100.0%) | 17/17 (100.0%) |
| Anomaly flag accuracy | 3/17 (17.6%) | 13/17 (76.5%) | 13/17 (76.5%) |
| Anomaly precision | 3/3 (100.0%) | 11/12 (91.7%) | 11/12 (91.7%) |
| Anomaly recall (all true anomalies) | 3/14 (21.4%) | 11/14 (78.6%) | 11/14 (78.6%) |
| False alarm rate (controls with flags) | N/A (0/0) | 1/3 (33.3%) | 1/3 (33.3%) |
| Normal-control flag coverage | 0/3 (0.0%) | 3/3 (100.0%) | 3/3 (100.0%) |
| Cause type correct (true anomalies) | 3/14 (21.4%) | 7/14 (50.0%) | 8/14 (57.1%) |
| Driver dimension + member correct | 2/14 (14.3%) | 6/14 (42.9%) | 7/14 (50.0%) |
| Cause + driver jointly correct | 2/14 (14.3%) | 6/14 (42.9%) | 6/14 (42.9%) |
| All three KPI values correct | 3/17 (17.6%) | 9/17 (52.9%) | 9/17 (52.9%) |
| Explicit user-hypothesis verdict correct | 1/5 (20.0%) | 3/5 (60.0%) | 4/5 (80.0%) |
| SQL attempt execution success | 46/46 (100.0%) | 31/35 (88.6%) | 31/33 (93.9%) |

| Saved-output outcome | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| TP | 3 | 11 | 11 |
| FP | 0 | 1 | 1 |
| FN | 1 | 3 | 3 |
| TN | 0 | 2 | 2 |
| U+ | 10 | 0 | 0 |
| U- | 3 | 0 | 0 |

## Original end-to-end comparison

| Original end-to-end metric (unchanged) | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Accepted answer coverage | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Strict full success | 2/17 (11.8%) | 3/17 (17.6%) | 3/17 (17.6%) |
| Delivered anomaly recall | 3/14 (21.4%) | 6/14 (42.9%) | 5/14 (35.7%) |
| Delivered cause + driver correct | 2/14 (14.3%) | 5/14 (35.7%) | 5/14 (35.7%) |
| Delivered KPI correctness | 3/17 (17.6%) | 5/17 (29.4%) | 4/17 (23.5%) |

## Field-level checks

| Field | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| metric | 3/17 (17.6%) | 16/17 (94.1%) | 16/17 (94.1%) |
| anomaly_exists | 3/17 (17.6%) | 13/17 (76.5%) | 13/17 (76.5%) |
| current_period_value | 3/17 (17.6%) | 9/17 (52.9%) | 9/17 (52.9%) |
| comparison_period_value | 3/17 (17.6%) | 11/17 (64.7%) | 11/17 (64.7%) |
| baseline_8p_mean | 3/17 (17.6%) | 11/17 (64.7%) | 11/17 (64.7%) |
| root_cause_type | 3/17 (17.6%) | 7/17 (41.2%) | 8/17 (47.1%) |
| main_driver.dimension | 2/17 (11.8%) | 8/17 (47.1%) | 9/17 (52.9%) |
| main_driver.value | 2/17 (11.8%) | 8/17 (47.1%) | 9/17 (52.9%) |
| hypothesis_check.verdict | 1/5 (20.0%) | 3/5 (60.0%) | 4/5 (80.0%) |

| Secondary joint reference | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| All applicable requested fields covered; extras ignored | 2/17 (11.8%) | 3/17 (17.6%) | 4/17 (23.5%) |

The joint reference is supplementary, not the primary score.

| Recorded resource use (unchanged) | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Mean process seconds | 2.5 | 31.2 | 35.2 |
| Mean tool calls | 3.59 | 3.06 | 2.94 |
| Model requests | 0 | 89 | 110 |
| Input tokens | 0 | 928,478 | 875,580 |
| Output tokens | 0 | 35,460 | 44,448 |
| Total tokens | 0 | 963,938 | 920,028 |
