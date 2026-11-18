# Single-agent investigation

Status: failed_checks

Why did US revenue drop sharply compared with last week?

## Explanation

The US revenue decline is attributed to weaker performance in the named channel relative to its own long-term baseline, while other channels did not exhibit the same degree of weakness. This points to a channel-specific weakness rather than a broad market failure.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 100.41% of the overall change (Q2).

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 31,027.98 | 42,195.44 | 41,619.69 | Q2 |
| Channel Email | revenue | money | 3,829.53 | 3,717.64 | 3,733.42 | Q2 |
| Channel Email | contribution_to_baseline_change | % | -0.91 | N/A | N/A | Q2 |
| Channel Display | revenue | money | 2,122.95 | 2,129.19 | 2,102.07 | Q2 |
| Channel Display | contribution_to_baseline_change | % | -0.20 | N/A | N/A | Q2 |
| Channel Organic | revenue | money | 6,218.99 | 6,354.78 | 6,218.23 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | -0.01 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 4,492.61 | 4,627.74 | 4,566.49 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | 0.70 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 14,363.90 | 25,366.09 | 24,999.48 | Q2 |
| Channel Search | contribution_to_baseline_change | % | 100.41 | N/A | N/A | Q2 |
| Channel Search (Adwords) | sessions | sessions | 664 | 1,130 | 1,113.5 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 200 | 339 | 334 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 30.12 | 30.00 | 30.00 | Q3 |
| Channel Email (Email) | sessions | sessions | 125 | 127 | 125.25 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 50 | 51 | 50.12 | Q3 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.16 | 40.02 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 244 | 248 | 244 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 61 | 62 | 61 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 234 | 240 | 238.12 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 82 | 84 | 83.38 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 35.04 | 35.00 | 35.01 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 233 | 233 | 231 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 28 | 28 | 27.75 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 12.02 | 12.02 | 12.01 | Q3 |

Checks / limitations:
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='Search', with week_start; country totals are insufficient.
