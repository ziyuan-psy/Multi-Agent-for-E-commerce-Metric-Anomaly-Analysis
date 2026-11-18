# Fixed SQL playbook investigation

Status: completed

US revenue is down this week. Did we lose traffic?

## Explanation

Chrome's session volume remained near its eight-week baseline. Chrome's own conversion rate was below its eight-week baseline.

The query evidence does not support the proposed explanation.

The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 61.72% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 37,457.83 | 42,195.44 | 41,619.69 | Q3 |
| Channel Organic | revenue | money | 5,979.39 | 6,354.78 | 6,218.23 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 5.74 | N/A | N/A | Q3 |
| Channel Email | revenue | money | 3,474.55 | 3,717.64 | 3,733.42 | Q3 |
| Channel Email | contribution_to_baseline_change | % | 6.22 | N/A | N/A | Q3 |
| Channel Display | revenue | money | 1,655.33 | 2,129.19 | 2,102.07 | Q3 |
| Channel Display | contribution_to_baseline_change | % | 10.73 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 3,917.76 | 4,627.74 | 4,566.49 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 15.59 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 22,430.80 | 25,366.09 | 24,999.48 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 61.72 | N/A | N/A | Q3 |
| Revenue decomposition | orders | count | 437 | 496 | 489.75 | Q4 |
| Revenue decomposition | units | count | 642 | 720 | 712.88 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.47 | 1.45 | 1.46 | Q4 |
| Revenue decomposition | avg_unit_price | money | 58.35 | 58.60 | 58.39 | Q4 |
| Revenue decomposition | aov | money | 85.72 | 85.07 | 84.98 | Q4 |
| Channel Search (Adwords) | sessions | sessions | 1,107 | 1,130 | 1,113.5 | Q5 |
| Channel Search (Adwords) | purchase_sessions | sessions | 297 | 339 | 334 | Q5 |
| Channel Search (Adwords) | conversion_rate | % | 26.83 | 30.00 | 30.00 | Q5 |
| Channel Email (Email) | sessions | sessions | 125 | 127 | 125.25 | Q5 |
| Channel Email (Email) | purchase_sessions | sessions | 45 | 51 | 50.12 | Q5 |
| Channel Email (Email) | conversion_rate | % | 36.00 | 40.16 | 40.02 | Q5 |
| Channel Facebook (Facebook) | sessions | sessions | 244 | 248 | 244 | Q5 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 54 | 62 | 61 | Q5 |
| Channel Facebook (Facebook) | conversion_rate | % | 22.13 | 25.00 | 25.00 | Q5 |
| Channel Organic (Organic) | sessions | sessions | 234 | 240 | 238.12 | Q5 |
| Channel Organic (Organic) | purchase_sessions | sessions | 75 | 84 | 83.38 | Q5 |
| Channel Organic (Organic) | conversion_rate | % | 32.05 | 35.00 | 35.01 | Q5 |
| Channel Display (YouTube) | sessions | sessions | 233 | 233 | 231 | Q5 |
| Channel Display (YouTube) | purchase_sessions | sessions | 25 | 28 | 27.75 | Q5 |
| Channel Display (YouTube) | conversion_rate | % | 10.73 | 12.02 | 12.01 | Q5 |
| Browser Chrome | sessions | sessions | 970 | 987 | 975.75 | Q6 |
| Browser Chrome | purchase_sessions | sessions | 219 | 281 | 277.88 | Q6 |
| Browser Chrome | conversion_rate | % | 22.58 | 28.47 | 28.48 | Q6 |
| Browser Firefox | sessions | sessions | 391 | 395 | 390.12 | Q6 |
| Browser Firefox | purchase_sessions | sessions | 112 | 113 | 111.25 | Q6 |
| Browser Firefox | conversion_rate | % | 28.64 | 28.61 | 28.52 | Q6 |
| Browser IE | sessions | sessions | 96 | 101 | 97.88 | Q6 |
| Browser IE | purchase_sessions | sessions | 26 | 29 | 28 | Q6 |
| Browser IE | conversion_rate | % | 27.08 | 28.71 | 28.60 | Q6 |
| Browser Other | sessions | sessions | 98 | 99 | 97.38 | Q6 |
| Browser Other | purchase_sessions | sessions | 28 | 28 | 27.62 | Q6 |
| Browser Other | conversion_rate | % | 28.57 | 28.28 | 28.37 | Q6 |
| Browser Safari | sessions | sessions | 388 | 396 | 390.75 | Q6 |
| Browser Safari | purchase_sessions | sessions | 111 | 113 | 111.5 | Q6 |
| Browser Safari | conversion_rate | % | 28.61 | 28.54 | 28.53 | Q6 |
