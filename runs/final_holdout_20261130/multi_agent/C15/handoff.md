# Human review handoff

Status: failed_checks

Question: Why did the UK's order count fall this week?

Target: orders; country: United Kingdom

Tool budget: 3/15

## Checked evidence

- Q2: get_orders; overall anomaly flag = True

## Tool errors

- Q3: Use get_sessions(country) for session/conversion evidence; its SQL is executed by code.

## Open issues

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level evidence to distinguish traffic vs. conversion. The recorded results do not include get_sessions(country) for United Kingdom; you need session-level data (sessions, purchase_sessions, conversion_rate) by week to support the proposed mechanism.
- Missing session-level evidence to attribute the UK order drop to traffic vs conversion. Require get_sessions(country) to confirm whether traffic dropped and/or conversion declined. Exact missing tool: get_sessions.
- Missing session-level evidence to distinguish traffic vs. conversion. The recorded results do not include get_sessions(country) for United Kingdom; you need session-level data (sessions, purchase_sessions, conversion_rate) by week to support the proposed mechanism.

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
