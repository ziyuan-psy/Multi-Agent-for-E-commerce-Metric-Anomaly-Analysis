# Human review handoff

Status: failed_checks

Question: Why did China's average delivery time increase this week?

Target: avg_delivery_days; country: China

Tool budget: 1/15

## Checked evidence

- Q1: get_sessions

## Open issues

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- Verifier: Missing tool to validate delivery-time hypothesis: please run get_shipping_times to obtain shipping/delivery metrics and confirm if fulfillment delays align with the observed increase.
- Missing tool results to verify delivery-time drivers. Please run get_shipping_times (delivery/fulfillment timing) and supported checks (get_orders, get_sessions) to confirm whether the increase in avg_delivery_days in China is due to fulfillment delays vs. traffic/traffic-mix effects.
- Missing tool to validate delivery-time hypothesis: please run get_shipping_times to obtain shipping/delivery metrics and confirm if fulfillment delays align with the observed increase.

## Suggested follow-up queries

- get_sessions

Inspect queries.json and state.json, then decide whether to investigate further or abstain.
