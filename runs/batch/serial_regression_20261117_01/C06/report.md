# Single-agent investigation

Status: failed_checks

Why did Brazil's revenue rise compared with last week? Was it caused by a drop in the Google channel?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall Brasil scope and analysis periods; no calendar attribution is made.

Facebook has the largest same-direction revenue contribution versus the eight-week mean: 99.72% of the overall change (Q4).

Revenue = orders × units per order × average unit price is verified per week (Q5). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 32,069.52 | 27,319.89 | 27,004.91 | Q4 |
| Channel Facebook | revenue | money | 11,740.23 | 6,875.81 | 6,689.70 | Q4 |
| Channel Facebook | contribution_to_baseline_change | % | 99.72 | N/A | N/A | Q4 |
| Channel Search | revenue | money | 12,340.43 | 12,428.52 | 12,224.20 | Q4 |
| Channel Search | contribution_to_baseline_change | % | 2.29 | N/A | N/A | Q4 |
| Channel Display | revenue | money | 1,880.95 | 1,853.45 | 1,880.46 | Q4 |
| Channel Display | contribution_to_baseline_change | % | 0.01 | N/A | N/A | Q4 |
| Channel Email | revenue | money | 2,390.77 | 2,445.76 | 2,428.79 | Q4 |
| Channel Email | contribution_to_baseline_change | % | -0.75 | N/A | N/A | Q4 |
| Channel Organic | revenue | money | 3,717.14 | 3,716.35 | 3,781.75 | Q4 |
| Channel Organic | contribution_to_baseline_change | % | -1.28 | N/A | N/A | Q4 |
| Revenue decomposition | orders | count | 375 | 322 | 317.75 | Q5 |
| Revenue decomposition | units | count | 544 | 459 | 459.62 | Q5 |
| Revenue decomposition | units_per_order | decimal | 1.45 | 1.43 | 1.45 | Q5 |
| Revenue decomposition | avg_unit_price | money | 58.95 | 59.52 | 58.76 | Q5 |
| Revenue decomposition | aov | money | 85.52 | 84.84 | 84.99 | Q5 |
| Channel Search (Adwords) | sessions | sessions | 547 | 553 | 544.62 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 164 | 166 | 163.38 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 29.98 | 30.02 | 30.00 | Q3 |
| Channel Email (Email) | sessions | sessions | 80 | 83 | 81.88 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 32 | 33 | 32.62 | Q3 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 39.76 | 39.85 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 612 | 364 | 358 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 153 | 91 | 89.5 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 146 | 146 | 143.75 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 51 | 51 | 50.25 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 34.93 | 34.93 | 34.96 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 208 | 208 | 209.12 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 25 | 25 | 25.12 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 12.02 | 12.02 | 12.01 | Q3 |
| Browser Chrome | sessions | sessions | 797 | 677 | 669.25 | Q6 |
| Browser Chrome | purchase_sessions | sessions | 215 | 183 | 180.5 | Q6 |
| Browser Chrome | conversion_rate | % | 26.98 | 27.03 | 26.97 | Q6 |
| Browser Firefox | sessions | sessions | 316 | 272 | 268 | Q6 |
| Browser Firefox | purchase_sessions | sessions | 84 | 74 | 72.62 | Q6 |
| Browser Firefox | conversion_rate | % | 26.58 | 27.21 | 27.10 | Q6 |
| Browser IE | sessions | sessions | 82 | 66 | 66.5 | Q6 |
| Browser IE | purchase_sessions | sessions | 22 | 17 | 17.75 | Q6 |
| Browser IE | conversion_rate | % | 26.83 | 25.76 | 26.69 | Q6 |
| Browser Other | sessions | sessions | 78 | 69 | 66.88 | Q6 |
| Browser Other | purchase_sessions | sessions | 19 | 19 | 18.25 | Q6 |
| Browser Other | conversion_rate | % | 24.36 | 27.54 | 27.28 | Q6 |
| Browser Safari | sessions | sessions | 320 | 270 | 266.75 | Q6 |
| Browser Safari | purchase_sessions | sessions | 85 | 73 | 71.75 | Q6 |
| Browser Safari | conversion_rate | % | 26.56 | 27.04 | 26.90 | Q6 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.
