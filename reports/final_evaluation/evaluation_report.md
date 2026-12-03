# Final evaluation — component-level content diagnostics

Frozen system commit: `7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`. Existing 51 case-method runs only; no rerun, new model call, SQL query or system/prompt modification.

## Why there are two score views

The original experiment reported accepted end-to-end outputs and a strict nine-field success criterion. After viewing those results, a supplementary content rubric was adopted: score required diagnostic components separately, ignore unsolicited hypotheses where gold has none, and remove publication checks as prerequisites for content credit. This revision is explicitly post-run; original results and definitions are preserved unchanged in [the legacy report](../final_evaluation_legacy_end_to_end/evaluation_report.md).

## Inputs, anomaly definition and labels

The frozen holdout contains 17 synthetic TheLook-schema cases: 14 anomalies and three controls, selected from the existing 38-train/17-test split. An anomaly is an absolute relative change above 5% against the arithmetic mean of eight prior complete weekly KPI values; current week is excluded. Ratio KPIs average weekly rates. WoW is descriptive only. Controlled injections and SQL calculations/self-checks produce the labels. No test labels or scoring feedback entered a rerun or modified prompt.

## Revised content rules

1. Use the saved prediction object; if absent, use the final saved model_prediction. Never choose the best intermediate draft or combine objects.
2. Each applicable required field receives independent credit. Extra keys and no-user-hypothesis material do not reduce core scores. Explicit hypotheses are still evaluated on the five applicable cases.
3. Existing numeric tolerances and cause/driver labels remain unchanged. Missing numeric fields are not filled from queries, traces, weekly summaries or snapshots. Category localization is distinct from identifying a price mechanism.
4. Runtime status, exit code and report acceptance do not gate content metrics. This includes unpublished drafts and measures recorded diagnostic content, not successfully delivered answers.
5. Field/flag matches do not establish correct scope or fully grounded reasoning. Metric identification, KPI differences, contradictions, missing evidence and original delivery outcomes remain visible.

Full rules: [content_protocol.json](content_protocol.json). Original frozen execution protocol: [protocol.json](../../_evaluation/protocol.json).

## Content metrics — primary presentation table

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

## Saved-output detection outcomes

| Saved-output outcome | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| TP | 3 | 11 | 11 |
| FP | 0 | 1 | 1 |
| FN | 1 | 3 | 3 |
| TN | 0 | 2 | 2 |
| U+ | 10 | 0 | 0 |
| U- | 3 | 0 | 0 |

U+ and U− mean no saved anomaly flag on positive and negative cases. The fixed SQL method provides only four saved predictions and answers none of the three controls: its precision is based on three alarms and its answered-control false-alarm rate is undefined. Both LLM methods have saved flags for all 17 cases after including unpublished drafts; both now have one FP and three FNs. The original two-agent zero delivered false alarms was a publication outcome, not correct classification of all controls.

## Original implementation-level end-to-end comparison — unchanged

| Original end-to-end metric (unchanged) | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Accepted answer coverage | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Strict full success | 2/17 (11.8%) | 3/17 (17.6%) | 3/17 (17.6%) |
| Delivered anomaly recall | 3/14 (21.4%) | 6/14 (42.9%) | 5/14 (35.7%) |
| Delivered cause + driver correct | 2/14 (14.3%) | 5/14 (35.7%) | 5/14 (35.7%) |
| Delivered KPI correctness | 3/17 (17.6%) | 5/17 (29.4%) | 4/17 (23.5%) |

These outcomes retain the original gates and original handling of no-hypothesis cases. Do not replace or relabel them with content scores. Original accepted answers: fixed SQL 4/17, single agent 10/17, two agents 6/17. Strict full successes remain 2/17, 3/17 and 3/17.

## Field details and a secondary joint reference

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

Ignoring extra hypotheses gives C25 two-agent credit for all applicable requested fields. The joint reference remains a demanding conjunction and is not the headline content measure. Gold-null hypotheses are excluded, not counted as automatic successes.

## Resource use — no additional inference cost

| Recorded resource use (unchanged) | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Mean process seconds | 2.5 | 31.2 | 35.2 |
| Mean tool calls | 3.59 | 3.06 | 2.94 |
| Model requests | 0 | 89 | 110 |
| Input tokens | 0 | 928,478 | 875,580 |
| Output tokens | 0 | 35,460 | 44,448 |
| Total tokens | 0 | 963,938 | 920,028 |

All recorded failed-run and Verifier usage is retained. USD estimates are omitted because an effective course/Portkey tariff was not supplied. Offline rescoring does not alter the original request, runtime or token measurements.

## Interpreting this run

Both agent systems have identical flag precision/recall in the saved content. The two-agent method has one additional cause-type match and one additional explicit-hypothesis match; cause-plus-driver accuracy and three-KPI accuracy are tied. It still delivers fewer accepted answers. These are small single-run differences between complete systems with different internal revision limits, prompts and checks, not an isolated or statistically established Verifier advantage.

The remaining bottlenecks include question scope, metric selection, evidence availability/integration, mechanism classification and localization. Report consistency and successful SQL execution alone do not establish question correctness. No semantic LLM judge, prose-based answer recovery or new adversarial tests were introduced.

## Evidence

- [Pre-ready result tables](pre_results_table.md) and [Chinese presentation notes](pre_notes_zh.md).
- [Per-case outcomes](case_table.md), [machine-readable content scores](case_results.json), [case narratives](presentation_cases.md), and [failure/partial-success analysis](failure_analysis.md).
- [Original end-to-end metrics](../final_evaluation_legacy_end_to_end/metrics_table.md), [original audit](../final_evaluation_legacy_end_to_end/evaluation_audit.json), and [offline replay audit](offline_scoring_audit.json).

The shared synthetic base, only three normal controls, one execution per case, revised post-run rubric, and inclusion of unpublished drafts limit generalization. No claim of production reliability or a statistically significant multi-agent improvement is supported.
