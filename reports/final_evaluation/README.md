# Final evaluation evidence

Start with [pre-ready results](pre_results_table.md), [Chinese speaking notes](pre_notes_zh.md),
and the [full report](evaluation_report.md). This directory contains **post-run component-level diagnostics**;
[the initial end-to-end evaluation](../final_evaluation_legacy_end_to_end/README.md) is preserved separately.

## What was run

- Frozen system: `7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`.
- Fixed SQL playbook, single-agent Investigator, and Investigator + Verifier.
- The same 17 held-out cases (14 anomalies, three controls), one execution per method/case: **51 runs**.
- Identical input snapshots/questions and a 15-tool-call ceiling. Existing internal revision limits were retained.
- No case removal, manual model rerun, system/prompt repair, new narrative judge or additional guardrail experiment.
- Numerical gold values use the original per-case tolerances. SQL execution and report consistency are separate from semantic correctness.

## Rubric history and interpretation

The proposal listed separate detection, root-cause, KPI/evidence and resource measures. During development,
the implementation acquired a strict acceptance check: all nine gold fields correct, runtime completed,
and report acceptance. The first final evaluation used that check and delivery-gated component aggregates.
It was **not a nine-field rule specified in the proposal**.

After reviewing those results, component-level content scoring was added to the same saved outputs:

1. Use saved `prediction`, or the final saved `model_prediction` if no prediction object exists. Do not choose an earlier/best draft.
2. Give credit independently for correct requested fields, without a runtime/report-pass prerequisite.
3. Ignore extra keys and unsolicited hypotheses when gold has no user hypothesis; score explicit hypotheses on five cases only.
4. Do not reconstruct missing KPI values from SQL, snapshots or prose. Keep the original numeric tolerances and cause/driver labels.
5. Preserve contradictions, evidence problems and delivery failures alongside content scores. A flag match can coexist with wrong scope or unsupported reasoning.

These scores **include unpublished drafts** and do not represent successful delivery. The rubric revision is
post-run supplementary analysis, not a new independent holdout experiment or a statistically established Verifier advantage.

| Measure | Fixed SQL | Single agent | Two agents |
|---|---:|---:|---:|
| Content anomaly precision | 3/3 | 11/12 | 11/12 |
| Content anomaly recall | 3/14 | 11/14 | 11/14 |
| Cause type correct | 3/14 | 7/14 | 8/14 |
| Cause + driver correct | 2/14 | 6/14 | 6/14 |
| All three KPI values correct | 3/17 | 9/17 | 9/17 |
| Original strict full success | 2/17 | 3/17 | 3/17 |

Fixed SQL produced only four saved diagnostic objects and no flags for the three normal controls;
its zero observed false alarms do not establish correct normal-case classification. Both agent methods'
saved content has TP=11, FP=1, FN=3, TN=2.

## Files

| File | Purpose |
|---|---|
| [evaluation_report.md](evaluation_report.md) | Protocol, component metrics, original comparison, resource use and limitations |
| [pre_results_table.md](pre_results_table.md), [pre_notes_zh.md](pre_notes_zh.md) | Slides-ready tables and speaking notes |
| [metrics_table.md](metrics_table.md), [metrics.json](metrics.json) | Human-readable and machine-readable aggregates |
| [case_table.md](case_table.md), [case_results.json](case_results.json) | All 51 case/method results with field checks and prediction provenance |
| [presentation_cases.md](presentation_cases.md) | C25 extra-information example; C39 partial credit; C29 localization; C49 false alarm; C33 miss; C12 evidence |
| [failure_analysis.md](failure_analysis.md) | Required-field errors, missing values and delivery issues with trace links |
| [content_protocol.json](content_protocol.json) | Explicit content scoring rules |
| [offline_scoring_audit.json](offline_scoring_audit.json) | Verification that offline replay preserved all saved inputs |

All [663 original run artifacts](../../runs/final_holdout_20261130/README.md) are included, not just selected successes.
Historical run/audit metadata is in [`_evaluation/`](../../_evaluation/README.md).
The historical `evidence_package.json` receipts describe local archives; no zip archive is needed for replay.

## Offline reproduction

Only Python 3.10+ and PyYAML are needed. No API credentials, `.env`, model SDK, DuckDB, local zip,
restored CSV snapshots or access to the original author's drive is needed.

```bash
python scripts/score_saved_outputs.py --check
python scripts/score_saved_outputs.py
```

`--check` recomputes scores, compares the metrics/per-case JSON, validates report links and verifies saved-input hashes,
without writing files. The other command rebuilds the generated reports in this directory. Both commands resolve
inputs relative to the script's repository root, regardless of the working directory.

Use `--output-dir reports/final_evaluation_preview` for a separate regenerated report directory.
Output directories must be direct children of `reports/`; the legacy archive cannot be an output destination.
The scorer is scoped to this frozen 17-case experiment, not arbitrary new agent runs.

## Portability and limits

Historical traces and audit receipts retain their recorded absolute paths as evidence; the offline script never uses
those paths to locate inputs. The saved-input manifest normalizes CRLF/LF only for cross-platform Git checkouts;
all other text bytes are verified. Model requests, usage and original statuses are not changed by report regeneration.

The small synthetic holdout, shared base, three normal controls, one execution per case and inclusion of unpublished
drafts limit generalization. Content matching is not a full narrative or evidence-grounding assessment.
