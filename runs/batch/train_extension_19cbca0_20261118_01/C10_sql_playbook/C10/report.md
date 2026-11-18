# Fixed SQL playbook investigation

Status: completed

Why did South Korea's revenue jump this week?

## Explanation

Search's revenue was above its eight-week baseline. Search's session volume was above its eight-week baseline. Search's own conversion rate remained near its eight-week baseline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall South Korea scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 97.81% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 11,030.62 | 9,909.71 | 9,694.90 | Q3 |
| Channel Search | revenue | money | 7,319.03 | 6,102.31 | 6,012.52 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 97.81 | N/A | N/A | Q3 |
| Channel Display | revenue | money | 499.64 | 509.73 | 474.15 | Q3 |
| Channel Display | contribution_to_baseline_change | % | 1.91 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 1,020.82 | 1,010.62 | 996.00 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 1.86 | N/A | N/A | Q3 |
| Channel Email | revenue | money | 752.25 | 760.35 | 761.16 | Q3 |
| Channel Email | contribution_to_baseline_change | % | -0.67 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 1,438.88 | 1,526.70 | 1,451.07 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | -0.91 | N/A | N/A | Q3 |
| Revenue decomposition | orders | count | 132 | 117 | 114.38 | Q4 |
| Revenue decomposition | units | count | 190 | 167 | 166.62 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.44 | 1.43 | 1.46 | Q4 |
| Revenue decomposition | avg_unit_price | money | 58.06 | 59.34 | 58.19 | Q4 |
| Revenue decomposition | aov | money | 83.57 | 84.70 | 84.76 | Q4 |
| Channel Search (Adwords) | sessions | sessions | 336 | 273 | 269.25 | Q5 |
| Channel Search (Adwords) | purchase_sessions | sessions | 101 | 82 | 80.75 | Q5 |
| Channel Search (Adwords) | conversion_rate | % | 30.06 | 30.04 | 29.99 | Q5 |
| Channel Email (Email) | sessions | sessions | 25 | 27 | 25.75 | Q5 |
| Channel Email (Email) | purchase_sessions | sessions | 10 | 11 | 10.38 | Q5 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.74 | 40.28 | Q5 |
| Channel Facebook (Facebook) | sessions | sessions | 52 | 52 | 52 | Q5 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 13 | 13 | 13 | Q5 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q5 |
| Channel Organic (Organic) | sessions | sessions | 57 | 57 | 55.12 | Q5 |
| Channel Organic (Organic) | purchase_sessions | sessions | 20 | 20 | 19.38 | Q5 |
| Channel Organic (Organic) | conversion_rate | % | 35.09 | 35.09 | 35.15 | Q5 |
| Channel Display (YouTube) | sessions | sessions | 58 | 58 | 54 | Q5 |
| Channel Display (YouTube) | purchase_sessions | sessions | 7 | 7 | 6.5 | Q5 |
| Channel Display (YouTube) | conversion_rate | % | 12.07 | 12.07 | 12.03 | Q5 |
| Browser Chrome | sessions | sessions | 264 | 234 | 227.88 | Q6 |
| Browser Chrome | purchase_sessions | sessions | 76 | 66 | 64.75 | Q6 |
| Browser Chrome | conversion_rate | % | 28.79 | 28.21 | 28.41 | Q6 |
| Browser Firefox | sessions | sessions | 107 | 94 | 91.12 | Q6 |
| Browser Firefox | purchase_sessions | sessions | 29 | 27 | 26 | Q6 |
| Browser Firefox | conversion_rate | % | 27.10 | 28.72 | 28.53 | Q6 |
| Browser IE | sessions | sessions | 24 | 22 | 22 | Q6 |
| Browser IE | purchase_sessions | sessions | 8 | 6 | 6.25 | Q6 |
| Browser IE | conversion_rate | % | 33.33 | 27.27 | 28.37 | Q6 |
| Browser Other | sessions | sessions | 29 | 24 | 23.75 | Q6 |
| Browser Other | purchase_sessions | sessions | 8 | 7 | 6.88 | Q6 |
| Browser Other | conversion_rate | % | 27.59 | 29.17 | 28.95 | Q6 |
| Browser Safari | sessions | sessions | 104 | 93 | 91.38 | Q6 |
| Browser Safari | purchase_sessions | sessions | 30 | 27 | 26.12 | Q6 |
| Browser Safari | conversion_rate | % | 28.85 | 29.03 | 28.59 | Q6 |
