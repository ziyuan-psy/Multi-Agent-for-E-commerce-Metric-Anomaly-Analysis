# Two-agent investigation

Status: failed_checks

Why did US revenue fall this week?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 67.43% of the overall change (Q2).

Revenue = orders × units per order × average unit price is verified per week (Q5). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## KPI comparison

![Checked overall KPI comparison](chart.svg)

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 38,007.15 | 42,195.44 | 41,619.69 | Q2 |
| Channel Email | revenue | money | 3,628.26 | 3,717.64 | 3,733.42 | Q2 |
| Channel Email | contribution_to_baseline_change | % | 2.91 | N/A | N/A | Q2 |
| Channel Display | revenue | money | 1,975.17 | 2,129.19 | 2,102.07 | Q2 |
| Channel Display | contribution_to_baseline_change | % | 3.51 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 4,238.21 | 4,627.74 | 4,566.49 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | 9.09 | N/A | N/A | Q2 |
| Channel Organic | revenue | money | 5,602.13 | 6,354.78 | 6,218.23 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | 17.05 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 22,563.38 | 25,366.09 | 24,999.48 | Q2 |
| Channel Search | contribution_to_baseline_change | % | 67.43 | N/A | N/A | Q2 |
| Revenue decomposition | orders | count | 488 | 496 | 489.75 | Q5 |
| Revenue decomposition | units | count | 714 | 720 | 712.88 | Q5 |
| Revenue decomposition | units_per_order | decimal | 1.46 | 1.45 | 1.46 | Q5 |
| Revenue decomposition | avg_unit_price | money | 53.23 | 58.60 | 58.39 | Q5 |
| Revenue decomposition | aov | money | 77.88 | 85.07 | 84.98 | Q5 |
| Channel Search (Adwords) | sessions | sessions | 1,107 | 1,130 | 1,113.5 | Q4 |
| Channel Search (Adwords) | purchase_sessions | sessions | 332 | 339 | 334 | Q4 |
| Channel Search (Adwords) | conversion_rate | % | 29.99 | 30.00 | 30.00 | Q4 |
| Channel Email (Email) | sessions | sessions | 125 | 127 | 125.25 | Q4 |
| Channel Email (Email) | purchase_sessions | sessions | 50 | 51 | 50.12 | Q4 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.16 | 40.02 | Q4 |
| Channel Facebook (Facebook) | sessions | sessions | 244 | 248 | 244 | Q4 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 61 | 62 | 61 | Q4 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q4 |
| Channel Organic (Organic) | sessions | sessions | 234 | 240 | 238.12 | Q4 |
| Channel Organic (Organic) | purchase_sessions | sessions | 82 | 84 | 83.38 | Q4 |
| Channel Organic (Organic) | conversion_rate | % | 35.04 | 35.00 | 35.01 | Q4 |
| Channel Display (YouTube) | sessions | sessions | 233 | 233 | 231 | Q4 |
| Channel Display (YouTube) | purchase_sessions | sessions | 28 | 28 | 27.75 | Q4 |
| Channel Display (YouTube) | conversion_rate | % | 12.02 | 12.02 | 12.01 | Q4 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
