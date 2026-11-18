# Single-agent investigation

Status: failed_checks

Why did US revenue drop sharply compared with last week?

## Explanation

Explanation requires revision.





## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 100.41% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 31,027.98 | 42,195.44 | 41,619.69 | Q3 |
| Channel Email | revenue | money | 3,829.53 | 3,717.64 | 3,733.42 | Q3 |
| Channel Email | contribution_to_baseline_change | % | -0.91 | N/A | N/A | Q3 |
| Channel Display | revenue | money | 2,122.95 | 2,129.19 | 2,102.07 | Q3 |
| Channel Display | contribution_to_baseline_change | % | -0.20 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 6,218.99 | 6,354.78 | 6,218.23 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | -0.01 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 4,492.61 | 4,627.74 | 4,566.49 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 0.70 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 14,363.90 | 25,366.09 | 24,999.48 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 100.41 | N/A | N/A | Q3 |
| Revenue decomposition | orders | count | 376 | 496 | 489.75 | Q4 |
| Revenue decomposition | units | count | 537 | 720 | 712.88 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.43 | 1.45 | 1.46 | Q4 |
| Revenue decomposition | avg_unit_price | money | 57.78 | 58.60 | 58.39 | Q4 |
| Revenue decomposition | aov | money | 82.52 | 85.07 | 84.98 | Q4 |
| Browser Chrome | sessions | sessions | 750 | 987 | 975.75 | Q5 |
| Browser Chrome | purchase_sessions | sessions | 211 | 281 | 277.88 | Q5 |
| Browser Chrome | conversion_rate | % | 28.13 | 28.47 | 28.48 | Q5 |
| Browser Firefox | sessions | sessions | 300 | 395 | 390.12 | Q5 |
| Browser Firefox | purchase_sessions | sessions | 84 | 113 | 111.25 | Q5 |
| Browser Firefox | conversion_rate | % | 28.00 | 28.61 | 28.52 | Q5 |
| Browser IE | sessions | sessions | 75 | 101 | 97.88 | Q5 |
| Browser IE | purchase_sessions | sessions | 20 | 29 | 28 | Q5 |
| Browser IE | conversion_rate | % | 26.67 | 28.71 | 28.60 | Q5 |
| Browser Other | sessions | sessions | 76 | 99 | 97.38 | Q5 |
| Browser Other | purchase_sessions | sessions | 21 | 28 | 27.62 | Q5 |
| Browser Other | conversion_rate | % | 27.63 | 28.28 | 28.37 | Q5 |
| Browser Safari | sessions | sessions | 299 | 396 | 390.75 | Q5 |
| Browser Safari | purchase_sessions | sessions | 85 | 113 | 111.5 | Q5 |
| Browser Safari | conversion_rate | % | 28.43 | 28.54 | 28.53 | Q5 |

Checks / limitations:
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.
