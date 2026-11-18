# Single-agent investigation

Status: failed_checks

Total revenue dropped this week while orders held up. Did we cut prices?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 61.23% of the overall change (Q2).

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 159,791.20 | 190,945.27 | 184,217.05 | Q2 |
| Channel Display | revenue | money | 8,596.91 | 10,008.77 | 9,710.88 | Q2 |
| Channel Display | contribution_to_baseline_change | % | 4.56 | N/A | N/A | Q2 |
| Channel Email | revenue | money | 12,673.83 | 15,252.33 | 14,724.55 | Q2 |
| Channel Email | contribution_to_baseline_change | % | 8.40 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 16,912.74 | 19,953.22 | 19,796.29 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | 11.81 | N/A | N/A | Q2 |
| Channel Organic | revenue | money | 25,147.92 | 29,870.66 | 28,569.67 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | 14.01 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 96,459.80 | 115,860.29 | 111,415.67 | Q2 |
| Channel Search | contribution_to_baseline_change | % | 61.23 | N/A | N/A | Q2 |
| Channel Search (Adwords) | sessions | sessions | 4,949 | 5,159 | 4,971.75 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 1,485 | 1,548 | 1,491.5 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 30.01 | 30.01 | 30.00 | Q3 |
| Channel Email (Email) | sessions | sessions | 492 | 516 | 497 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 196 | 206 | 198 | Q3 |
| Channel Email (Email) | conversion_rate | % | 39.84 | 39.92 | 39.84 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 1,052 | 1,076 | 1,054.5 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 263 | 269 | 263.62 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 1,089 | 1,135 | 1,093.12 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 381 | 397 | 382.38 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 34.99 | 34.98 | 34.98 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 1,091 | 1,116 | 1,083.25 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 131 | 134 | 130 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 12.01 | 12.01 | 12.00 | Q3 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') if not already available. Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. A browser conversion loss uses root_cause_type='funnel_conversion_drop', main_driver.dimension='browser' and the affected browser name from the observed data; a revenue channel's contribution is not the browser mechanism.
