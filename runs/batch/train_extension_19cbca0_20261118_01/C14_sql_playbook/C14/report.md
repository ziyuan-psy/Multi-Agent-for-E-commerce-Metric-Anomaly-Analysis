# Fixed SQL playbook investigation

Status: completed

Why is China's revenue down so much this week?

## Explanation

Search's revenue was below its eight-week baseline. Search's session volume was below its eight-week baseline. Search's own conversion rate remained near its eight-week baseline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

Documented event matching China: China Double-11 pre-sale (2026-10-26 to 2026-11-01; comparison_period, baseline). A scope/time match alone does not establish causation.

Search has the largest same-direction revenue contribution versus the eight-week mean: 94.73% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 54,783.25 | 67,689.89 | 62,682.32 | Q3 |
| Channel Email | revenue | money | 4,327.64 | 4,774.68 | 4,369.90 | Q3 |
| Channel Email | contribution_to_baseline_change | % | 0.53 | N/A | N/A | Q3 |
| Channel Display | revenue | money | 3,052.76 | 3,395.17 | 3,128.76 | Q3 |
| Channel Display | contribution_to_baseline_change | % | 0.96 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 3,045.59 | 3,318.80 | 3,139.42 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 1.19 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 10,454.91 | 11,576.83 | 10,659.06 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 2.58 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 33,902.35 | 44,624.41 | 41,385.19 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 94.73 | N/A | N/A | Q3 |
| Revenue decomposition | orders | count | 633 | 797 | 738.38 | Q4 |
| Revenue decomposition | units | count | 918 | 1,158 | 1,071.5 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.45 | 1.45 | 1.45 | Q4 |
| Revenue decomposition | avg_unit_price | money | 59.68 | 58.45 | 58.50 | Q4 |
| Revenue decomposition | aov | money | 86.55 | 84.93 | 84.89 | Q4 |
| Channel Search (Adwords) | sessions | sessions | 1,459 | 1,993 | 1,846.62 | Q5 |
| Channel Search (Adwords) | purchase_sessions | sessions | 438 | 598 | 554 | Q5 |
| Channel Search (Adwords) | conversion_rate | % | 30.02 | 30.01 | 30.00 | Q5 |
| Channel Email (Email) | sessions | sessions | 145 | 160 | 146.88 | Q5 |
| Channel Email (Email) | purchase_sessions | sessions | 58 | 64 | 58.75 | Q5 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.00 | 40.00 | Q5 |
| Channel Facebook (Facebook) | sessions | sessions | 164 | 180 | 168 | Q5 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 41 | 45 | 42 | Q5 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q5 |
| Channel Organic (Organic) | sessions | sessions | 400 | 440 | 408 | Q5 |
| Channel Organic (Organic) | purchase_sessions | sessions | 140 | 154 | 142.75 | Q5 |
| Channel Organic (Organic) | conversion_rate | % | 35.00 | 35.00 | 34.99 | Q5 |
| Channel Display (YouTube) | sessions | sessions | 350 | 375 | 349.12 | Q5 |
| Channel Display (YouTube) | purchase_sessions | sessions | 42 | 45 | 41.88 | Q5 |
| Channel Display (YouTube) | conversion_rate | % | 12.00 | 12.00 | 11.99 | Q5 |
| Browser Chrome | sessions | sessions | 1,261 | 1,573 | 1,458.75 | Q6 |
| Browser Chrome | purchase_sessions | sessions | 360 | 453 | 419.5 | Q6 |
| Browser Chrome | conversion_rate | % | 28.55 | 28.80 | 28.76 | Q6 |
| Browser Firefox | sessions | sessions | 503 | 629 | 583.5 | Q6 |
| Browser Firefox | purchase_sessions | sessions | 143 | 181 | 167.75 | Q6 |
| Browser Firefox | conversion_rate | % | 28.43 | 28.78 | 28.75 | Q6 |
| Browser IE | sessions | sessions | 124 | 158 | 146.25 | Q6 |
| Browser IE | purchase_sessions | sessions | 35 | 46 | 42 | Q6 |
| Browser IE | conversion_rate | % | 28.23 | 29.11 | 28.72 | Q6 |
| Browser Other | sessions | sessions | 127 | 158 | 146 | Q6 |
| Browser Other | purchase_sessions | sessions | 37 | 45 | 42 | Q6 |
| Browser Other | conversion_rate | % | 29.13 | 28.48 | 28.77 | Q6 |
| Browser Safari | sessions | sessions | 503 | 630 | 584.12 | Q6 |
| Browser Safari | purchase_sessions | sessions | 144 | 181 | 168.12 | Q6 |
| Browser Safari | conversion_rate | % | 28.63 | 28.73 | 28.78 | Q6 |
