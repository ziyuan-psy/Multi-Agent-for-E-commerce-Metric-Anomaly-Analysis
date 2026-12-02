# Human review handoff

Status: failed_checks

Question: Total revenue grew strongly this week. Is China the reason?

Target: revenue; country: China

Tool budget: 3/15

## Checked evidence

- Q2: get_revenue; overall anomaly flag = True
- Q3: get_sessions

## Draft hypotheses (unverified)

- Is China the reason? → supported (draft 1)
- Is China the reason? → supported (draft 2)

## Open issues

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- An anomalous metric cannot use a no_anomaly label. Select a mechanism supported by the observed session/conversion changes.

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
