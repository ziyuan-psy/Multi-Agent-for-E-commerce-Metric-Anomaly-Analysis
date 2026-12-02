# Single-agent investigation

Status: failed_checks

Why did Brazil's order count fall this week?

## Explanation

Brasil's non-cancelled order count was outside the normal range relative to its eight-week baseline. Its count was below the comparison week.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall Brasil scope and analysis periods; no calendar attribution is made.

## Verified numeric facts

Rates with unit % are displayed as percentages.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | orders | count | 282 | 322 | 317.75 | Q2 |

Checks / limitations:
- An anomaly report needs a main driver supported by a dimension breakdown; continue investigating.
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source=None, with week_start; country totals are insufficient.
