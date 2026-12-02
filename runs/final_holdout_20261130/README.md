# Saved final holdout runs

Frozen system: `7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`.
Three methods × 17 cases × one execution = **51 recorded case-method runs**.
The 663 original artifact files (about 2 MB) are copied byte-for-byte, including unsuccessful cases.
This README is added documentation, not an extra run.

```text
sql_playbook/   # 17 cases, zero LLM calls
single_agent/  # 17 cases
multi_agent/   # 17 cases, Investigator + Verifier
```

Each method directory contains the original `manifest.json`, `summary.json` and `summary.md`.
Each case folder preserves the saved result, queries/results, events, request usage, console log, gold checks,
report facts and report checks. Two-agent runs also preserve state, generated charts when available, and handoff
files for unresolved cases. Empty request logs for fixed SQL are intentional.

Runtime and gold/report checks here describe the original end-to-end execution. They have not been replaced by
the later component scores. See [content diagnostics](../../reports/final_evaluation/README.md) and
[the original report](../../reports/final_evaluation_legacy_end_to_end/README.md) for the two scoring views.

The offline command below reads these files only and does not rerun them:

```bash
python scripts/score_saved_outputs.py --check
```

Recorded local paths inside logs/manifests are historical text, not replay dependencies. No API credentials,
database files or restored CSV snapshots are required to inspect or score these artifacts.
