# Human review handoff

Status: failed_checks

Question: Why did Brazil's order count fall this week?

Target: orders; country: Brasil

Tool budget: 4/15

## Checked evidence

- Q2: get_orders; overall anomaly flag = True

## Tool errors

- Q3: Use get_sessions(country) for session/conversion evidence; its SQL is executed by code.

## Open issues

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level traffic evidence to confirm channel-traffic drop (requires get_sessions for Brasil). The recorded results include get_orders but the corresponding get_sessions data is not available due to the failure/absence of a successful get_sessions query.
- Missing get_sessions(country) results to support channel_traffic_drop hypothesis; cannot confirm channel contribution without session/conversion evidence.
- Missing session-level traffic evidence to confirm channel-traffic drop (requires get_sessions for Brasil). The recorded results include get_orders but the corresponding get_sessions data is not available due to the failure/absence of a successful get_sessions query.

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
