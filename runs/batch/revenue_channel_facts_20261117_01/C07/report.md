# Single-agent investigation

Status: failed_checks

US revenue is up this week. Did Google search traffic grow?

## Explanation

Email's revenue was above its eight-week baseline. Email's session volume was above its eight-week baseline. Email's own conversion rate remained near its eight-week baseline.

Search's revenue remained near its eight-week baseline. Search's session volume remained near its eight-week baseline. Search's own conversion rate remained near its eight-week baseline.

The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Email has the largest same-direction revenue contribution versus the eight-week mean: 103.84% of the overall change (Q1).

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 46,074.17 | 42,195.44 | 41,619.69 | Q1 |
| Channel Email | revenue | money | 8,359.18 | 3,717.64 | 3,733.42 | Q1 |
| Channel Email | contribution_to_baseline_change | % | 103.84 | N/A | N/A | Q1 |
| Channel Display | revenue | money | 2,122.95 | 2,129.19 | 2,102.07 | Q1 |
| Channel Display | contribution_to_baseline_change | % | 0.47 | N/A | N/A | Q1 |
| Channel Organic | revenue | money | 6,218.99 | 6,354.78 | 6,218.23 | Q1 |
| Channel Organic | contribution_to_baseline_change | % | 0.02 | N/A | N/A | Q1 |
| Channel Facebook | revenue | money | 4,492.61 | 4,627.74 | 4,566.49 | Q1 |
| Channel Facebook | contribution_to_baseline_change | % | -1.66 | N/A | N/A | Q1 |
| Channel Search | revenue | money | 24,880.44 | 25,366.09 | 24,999.48 | Q1 |
| Channel Search | contribution_to_baseline_change | % | -2.67 | N/A | N/A | Q1 |
| Channel Search (Adwords) | sessions | sessions | 1,107 | 1,130 | 1,113.5 | Q2 |
| Channel Search (Adwords) | purchase_sessions | sessions | 332 | 339 | 334 | Q2 |
| Channel Search (Adwords) | conversion_rate | % | 29.99 | 30.00 | 30.00 | Q2 |
| Channel Email (Email) | sessions | sessions | 276 | 127 | 125.25 | Q2 |
| Channel Email (Email) | purchase_sessions | sessions | 111 | 51 | 50.12 | Q2 |
| Channel Email (Email) | conversion_rate | % | 40.22 | 40.16 | 40.02 | Q2 |
| Channel Facebook (Facebook) | sessions | sessions | 244 | 248 | 244 | Q2 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 61 | 62 | 61 | Q2 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q2 |
| Channel Organic (Organic) | sessions | sessions | 234 | 240 | 238.12 | Q2 |
| Channel Organic (Organic) | purchase_sessions | sessions | 82 | 84 | 83.38 | Q2 |
| Channel Organic (Organic) | conversion_rate | % | 35.04 | 35.00 | 35.01 | Q2 |
| Channel Display (YouTube) | sessions | sessions | 233 | 233 | 231 | Q2 |
| Channel Display (YouTube) | purchase_sessions | sessions | 28 | 28 | 27.75 | Q2 |
| Channel Display (YouTube) | conversion_rate | % | 12.02 | 12.02 | 12.01 | Q2 |

Checks / limitations:
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') if not already available. Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. A browser conversion loss uses root_cause_type='funnel_conversion_drop', main_driver.dimension='browser' and the affected browser name from the observed data; a revenue channel's contribution is not the browser mechanism.
