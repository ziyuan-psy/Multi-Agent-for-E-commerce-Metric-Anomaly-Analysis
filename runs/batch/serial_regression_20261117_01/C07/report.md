# Single-agent investigation

Status: failed_checks

US revenue is up this week. Did Google search traffic grow?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Email has the largest same-direction revenue contribution versus the eight-week mean: 103.84% of the overall change (Q4).

Revenue = orders × units per order × average unit price is verified per week (Q5). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 46,074.17 | 42,195.44 | 41,619.69 | Q4 |
| Channel Email | revenue | money | 8,359.18 | 3,717.64 | 3,733.42 | Q4 |
| Channel Email | contribution_to_baseline_change | % | 103.84 | N/A | N/A | Q4 |
| Channel Display | revenue | money | 2,122.95 | 2,129.19 | 2,102.07 | Q4 |
| Channel Display | contribution_to_baseline_change | % | 0.47 | N/A | N/A | Q4 |
| Channel Organic | revenue | money | 6,218.99 | 6,354.78 | 6,218.23 | Q4 |
| Channel Organic | contribution_to_baseline_change | % | 0.02 | N/A | N/A | Q4 |
| Channel Facebook | revenue | money | 4,492.61 | 4,627.74 | 4,566.49 | Q4 |
| Channel Facebook | contribution_to_baseline_change | % | -1.66 | N/A | N/A | Q4 |
| Channel Search | revenue | money | 24,880.44 | 25,366.09 | 24,999.48 | Q4 |
| Channel Search | contribution_to_baseline_change | % | -2.67 | N/A | N/A | Q4 |
| Revenue decomposition | orders | count | 543 | 496 | 489.75 | Q5 |
| Revenue decomposition | units | count | 791 | 720 | 712.88 | Q5 |
| Revenue decomposition | units_per_order | decimal | 1.46 | 1.45 | 1.46 | Q5 |
| Revenue decomposition | avg_unit_price | money | 58.25 | 58.60 | 58.39 | Q5 |
| Revenue decomposition | aov | money | 84.85 | 85.07 | 84.98 | Q5 |
| Channel Search (Adwords) | sessions | sessions | 1,107 | 1,130 | 1,113.5 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 332 | 339 | 334 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 29.99 | 30.00 | 30.00 | Q3 |
| Channel Email (Email) | sessions | sessions | 276 | 127 | 125.25 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 111 | 51 | 50.12 | Q3 |
| Channel Email (Email) | conversion_rate | % | 40.22 | 40.16 | 40.02 | Q3 |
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
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- mix_shift concerns ratio denominator weights and is invalid for this additive metric. Read the existing browser period_summary and compare sessions with conversion-rate changes; do not repeat revenue queries.
