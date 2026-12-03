# Two-agent investigation

Status: failed_checks

Why did the UK's order count fall this week?

## Explanation

United Kingdom's non-cancelled order count was outside the normal range relative to its eight-week baseline. Its count was below the comparison week.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall United Kingdom scope and analysis periods; no calendar attribution is made.

## KPI comparison

![Checked overall KPI comparison](chart.svg)

## Verified numeric facts

Rates with unit % are displayed as percentages.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | orders | count | 80 | 99 | 97.5 | Q2 |

Checks / limitations:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level evidence to distinguish traffic vs. conversion. The recorded results do not include get_sessions(country) for United Kingdom; you need session-level data (sessions, purchase_sessions, conversion_rate) by week to support the proposed mechanism.
