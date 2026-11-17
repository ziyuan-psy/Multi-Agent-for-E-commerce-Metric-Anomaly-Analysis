# Single-agent investigation

Status: failed_checks

Why did Germany's revenue fall this week even though the order count looks about the same?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall Germany scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 52.23% of the overall change (Q4).

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 6,154.99 | 7,755.06 | 7,656.36 | Q4 |
| Channel Email | revenue | money | 501.08 | 680.06 | 604.82 | Q4 |
| Channel Email | contribution_to_baseline_change | % | 6.91 | N/A | N/A | Q4 |
| Channel Display | revenue | money | 258.44 | 259.55 | 372.29 | Q4 |
| Channel Display | contribution_to_baseline_change | % | 7.58 | N/A | N/A | Q4 |
| Channel Facebook | revenue | money | 501.31 | 679.39 | 750.90 | Q4 |
| Channel Facebook | contribution_to_baseline_change | % | 16.62 | N/A | N/A | Q4 |
| Channel Organic | revenue | money | 900.72 | 1,190.44 | 1,150.73 | Q4 |
| Channel Organic | contribution_to_baseline_change | % | 16.65 | N/A | N/A | Q4 |
| Channel Search | revenue | money | 3,993.44 | 4,945.62 | 4,777.62 | Q4 |
| Channel Search | contribution_to_baseline_change | % | 52.23 | N/A | N/A | Q4 |
| Channel Search (Adwords) | sessions | sessions | 213 | 217 | 212.88 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 64 | 65 | 63.88 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 30.05 | 29.95 | 30.01 | Q3 |
| Channel Email (Email) | sessions | sessions | 20 | 20 | 20 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 8 | 8 | 8 | Q3 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.00 | 40.00 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 40 | 40 | 40.5 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 10 | 10 | 10.12 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 46 | 46 | 44.12 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 16 | 16 | 15.38 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 34.78 | 34.78 | 34.85 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 42 | 42 | 42 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 5 | 5 | 5 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 11.90 | 11.90 | 11.90 | Q3 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Session evidence does not support the claimed traffic change versus its eight-week mean. Call get_sessions(country, dimension='browser') if not already available. Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. A browser conversion loss uses root_cause_type='funnel_conversion_drop', main_driver.dimension='browser' and the affected browser name from the observed data; a revenue channel's contribution is not the browser mechanism.
