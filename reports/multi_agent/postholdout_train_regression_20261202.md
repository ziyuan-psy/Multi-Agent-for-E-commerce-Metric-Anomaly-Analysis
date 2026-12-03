# Target and routing regression on selected training cases

This is a development check after the frozen holdout evaluation. It uses ten distinct **training** cases only. Earlier attempts on some cases failed; the table reports the latest run after the recorded fixes. These selected, repeatedly inspected cases are not an unbiased accuracy estimate. The original 17-case holdout results remain unchanged.

| Case | Path covered | Latest run | Gold fields | Full acceptance |
| --- | --- | --- | --- | --- |
| C04 | US return rate | `runs/batch/postholdout_other_paths_20261202/C04` | 9/9 | pass |
| C13 | Site-wide orders, China hypothesis, channel label mapping | `runs/batch/postholdout_orders_recheck_20261202/C13` | 9/9 | pass |
| C16 | Orders versus traffic and browser conversion | `runs/batch/postholdout_orders_recheck_20261202/C16` | 9/9 | pass |
| C23 | Revenue identity and basket size | `runs/batch/postholdout_orders_revenue_20261202/C23` | 9/9 | pass |
| C31 | Shipping time and distribution center | `runs/batch/postholdout_other_paths_20261202/C31` | 9/9 | pass |
| C32 | Delivery time and distribution center | `runs/batch/postholdout_delivery_channel_recheck_20261202/C32` | 9/9 | pass |
| C36 | Cancellation rate and country | `runs/batch/postholdout_other_paths_20261202/C36` | 9/9 | pass |
| C46 | No anomaly, US revenue and Facebook hypothesis | `runs/batch/postholdout_c46_final_20261202/C46` | 9/9 | pass |
| C50 | Site-wide no-anomaly cancellation rate | `runs/batch/postholdout_other_paths_20261202/C50` | 9/9 | pass |
| C51 | No-anomaly orders with a documented prior-week calendar effect | `runs/batch/postholdout_normal_recheck_20261202/C51` | 9/9 | pass |

All ten latest runs completed, passed 9/9 structured gold fields, and passed report acceptance. Each used at most four of the shared fifteen tool calls. The full unit suite passed 142 tests; the additional target-routing test added afterward also passed. Manual questions on the C23 training snapshot checked US units and AOV against independent SQL (620 units and AOV 74.005287) and verified a Women-department return-rate query.

No complete 38-case training run or new held-out run was performed. The frozen holdout result remains fixed SQL 2/17, single agent 3/17, two agent 3/17 under strict full acceptance. Further generalization claims require genuinely new cases and a fresh frozen evaluation.
