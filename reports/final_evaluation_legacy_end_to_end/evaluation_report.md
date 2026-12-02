# Final held-out evaluation

Frozen commit: `7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`. 3 methods × 17 held-out cases × one execution = 51 planned case executions.

Labels: 14 anomalous cases and 3 no-anomaly controls. All failures and unsupported cases remain in the denominator.

## Protocol and labeling

An anomaly is an absolute relative change greater than 5% against the arithmetic mean of the eight preceding complete weekly KPI values; the current week is excluded. Rate KPIs use weekly rates before averaging. WoW is descriptive only. Current period: 2026-W45; comparison: W44; baseline: W37–W44.

Snapshots are synthetic TheLook-schema data with controlled injections and no-anomaly controls. Gold is calculated using SQL and generator self-checks, rather than treating every injection as an anomaly. The exact frozen split, runtime packages, source hashes, database hashes, settings and metric definitions are in [protocol.json](../../_evaluation/protocol.json). Gold was read by the original offline scorer after each solver exited and by this summary only after all three batches finished.

No solver/prompt changes, manual retries, case deletion, additional guardrail experiments or holdout tuning were performed. The methods use identical public questions, snapshots and a 15-call ceiling. Original internal revision limits remain unchanged (single: up to two revisions; two agents: up to one). The two-agent context/schema/checks also differ, so this compares complete systems rather than isolating the Verifier's causal effect.

## Metrics

| Metric | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Completed | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Accepted answer coverage | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Full success | 2/17 (11.8%) | 3/17 (17.6%) | 3/17 (17.6%) |
| Precision (accepted alarms) | 3/3 (100.0%) | 6/7 (85.7%) | 5/5 (100.0%) |
| Recall (answered only) | 3/4 (75.0%) | 6/8 (75.0%) | 5/6 (83.3%) |
| Recall (end to end) | 3/14 (21.4%) | 6/14 (42.9%) | 5/14 (35.7%) |
| Missed or undelivered true anomalies | 11/14 (78.6%) | 8/14 (57.1%) | 9/14 (64.3%) |
| False alarms / all normal controls | 0/3 (0.0%) | 1/3 (33.3%) | 0/3 (0.0%) |
| Normal control answer coverage | 0/3 (0.0%) | 2/3 (66.7%) | 0/3 (0.0%) |
| False alarm rate (answered normal controls) | N/A (0/0) | 1/2 (50.0%) | N/A (0/0) |
| Root cause type, end to end | 3/14 (21.4%) | 5/14 (35.7%) | 5/14 (35.7%) |
| Root cause + driver top-1, end to end | 2/14 (14.3%) | 5/14 (35.7%) | 5/14 (35.7%) |
| All three KPI values correct, end to end | 3/17 (17.6%) | 5/17 (29.4%) | 4/17 (23.5%) |
| Evidence consistency, end to end | 4/17 (23.5%) | 10/17 (58.8%) | 6/17 (35.3%) |
| Explicit hypothesis verdict correct, end to end | 1/5 (20.0%) | 3/5 (60.0%) | 3/5 (60.0%) |
| SQL attempt success | 46/46 (100.0%) | 31/35 (88.6%) | 31/33 (93.9%) |

## Detection outcomes

| Outcome | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| TP | 3 | 6 | 5 |
| FP | 0 | 1 | 0 |
| FN | 1 | 2 | 1 |
| TN | 0 | 1 | 0 |
| U+ | 10 | 6 | 8 |
| U- | 3 | 1 | 3 |

TP/FP/FN/TN use accepted answers (exit zero, completed, passing independent report checks). U+ and U− are unresolved/undeliverable answers on positive and negative cases, respectively; they are never silently relabeled as normal. Conventional precision/answered-only recall are accompanied by coverage. End-to-end recall uses all true anomalies as the denominator, including U+. End-to-end root/KPI/evidence metrics count only accepted correct outputs; full success uses all 17 cases. Undefined ratios are N/A.

## Resource use

| Measure | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- |
| Mean recorded tool calls | 3.59 | 3.06 | 2.94 |
| Mean process seconds | 2.5 | 31.2 | 35.2 |
| Recorded model calls | 0 | 89 | 110 |
| Recorded input tokens | 0 | 928,478 | 875,580 |
| Recorded output tokens | 0 | 35,460 | 44,448 |
| Recorded total tokens | 0 | 963,938 | 920,028 |
| Cases with possibly incomplete usage | none | none | none |

Process time includes initialization and solver execution, excluding offline scoring; the frozen 600-second LLM timeout starts after initialization. Token/model/tool totals include recorded failed-run usage and all Verifier calls. Unknown/in-flight usage is flagged, not assumed zero. No USD cost is invented because an effective course/Portkey tariff was not supplied. The fixed SQL method makes zero LLM calls.

## Paired full-success comparison

| Single agent | Two agents | Cases |
| --- | --- | --- |
| True | True | 2 |
| True | False | 1 |
| False | True | 1 |
| False | False | 13 |

## Evidence and failure analysis

- [All case outcomes](case_table.md) and [machine-readable results](case_results.json).
- [Failure analysis with per-run trace links](failure_analysis.md).
- [Presentation examples](presentation_cases.md), selected by declared outcome rules rather than used to replace aggregate results.
- Original [fixed SQL batch](../../runs/final_holdout_20261130/sql_playbook/summary.md), [single-agent batch](../../runs/final_holdout_20261130/single_agent/summary.md), and [two-agent batch](../../runs/final_holdout_20261130/multi_agent/summary.md).
- [Post-run source/database integrity](../../_evaluation/integrity_after.json).

## Interpretation limits

The small synthetic holdout contains only three no-anomaly controls; one false alarm changes its false-alarm rate by one third. Zero observed false alarms with zero answered controls is not evidence of good specificity: consult the normal-control coverage, answered-only false-alarm rate (N/A when none), and U− counts. Cases share a base and are not independent real-world production events. One execution per case does not measure run-to-run reliability. Sequential timing can be affected by service load and cache behavior. Headline numbers are bound by code to SQL results, so numeric correctness measures the complete system rather than LLM arithmetic. Evidence checks validate selected scopes, numbers and report/trace consistency; SQL execution success does not by itself establish semantic correctness, and no unrestricted narrative or required-evidence judge was added. Predeclared failures are retained without development repairs.

[Chinese presentation notes and interpreted examples](pre_notes_zh.md).

| Case | Gold type | Fixed SQL | Single agent | Two agents |
| --- | --- | --- | --- | --- |
| C03 | category_return_spike | stopped; gold N/A | completed; 8/9 | completed; 8/9 |
| C05 | category_return_spike | stopped; gold N/A | completed; 4/9 | completed; 4/9 |
| C09 | channel_traffic_spike | stopped; gold N/A | completed; 6/9 | failed_checks; 2/9 |
| C12 | channel_traffic_drop | stopped; gold N/A | failed_checks; 8/9 | PASS |
| C15 | channel_traffic_drop | stopped; gold N/A | failed_checks; 7/9 | failed_checks; 7/9 |
| C19 | funnel_conversion_drop | stopped; gold N/A | failed_checks; 6/9 | failed_checks; 6/9 |
| C22 | aov_drop_basket_size | stopped; gold N/A | failed_checks; gold N/A | failed_checks; gold N/A |
| C25 | aov_drop_basket_size | stopped; gold N/A | failed_checks; 5/9 | completed; 8/9 |
| C29 | price_drop | completed; 7/9 | completed; 6/9 | failed_checks; 7/9 |
| C33 | fulfillment_delay_dc | completed; 1/9 | completed; 1/9 | failed_checks; 1/9 |
| C35 | fulfillment_delay_dc | stopped; gold N/A | failed_checks; gold N/A | failed_checks; gold N/A |
| C39 | country_cancel_spike | stopped; gold N/A | PASS | failed_checks; 8/9 |
| C42 | mix_shift | PASS | PASS | PASS |
| C45 | mix_shift | PASS | PASS | PASS |
| C49 | no_anomaly | stopped; gold N/A | completed; 1/9 | failed_checks; 2/9 |
| C52 | no_anomaly_calendar_effect | stopped; gold N/A | completed; 7/9 | failed_checks; 7/9 |
| C55 | no_anomaly_calendar_effect | stopped; gold N/A | failed_checks; gold N/A | failed_checks; gold N/A |
