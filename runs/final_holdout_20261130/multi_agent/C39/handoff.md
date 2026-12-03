# Human review handoff

Status: failed_checks

Question: Is the cancellation rate abnormal this week? If so, where is it coming from?

Target: cancel_rate; country: all countries

Tool budget: 3/15

## Checked evidence

- Q2: get_cancel_rates; overall anomaly flag = True
- Q3: get_cancel_rates

## Open issues

- The observed country's own cancellation-rate increase dominates its mix effect; use country_cancel_spike with the observed country.

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
