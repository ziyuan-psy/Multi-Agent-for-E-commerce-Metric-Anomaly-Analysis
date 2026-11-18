# Fixed SQL playbook investigation

Status: completed

Total revenue dropped this week while orders held up. Did we cut prices?

## Explanation

The fixed SQL rules found a change outside the expected baseline range.

The query evidence does not support the proposed explanation.

The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 61.23% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 159,791.20 | 190,945.27 | 184,217.05 | Q3 |
| Channel Display | revenue | money | 8,596.91 | 10,008.77 | 9,710.88 | Q3 |
| Channel Display | contribution_to_baseline_change | % | 4.56 | N/A | N/A | Q3 |
| Channel Email | revenue | money | 12,673.83 | 15,252.33 | 14,724.55 | Q3 |
| Channel Email | contribution_to_baseline_change | % | 8.40 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 16,912.74 | 19,953.22 | 19,796.29 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 11.81 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 25,147.92 | 29,870.66 | 28,569.67 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 14.01 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 96,459.80 | 115,860.29 | 111,415.67 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 61.23 | N/A | N/A | Q3 |
| Revenue decomposition | orders | count | 2,161 | 2,248 | 2,169.88 | Q4 |
| Revenue decomposition | units | count | 2,729 | 3,241 | 3,146 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.26 | 1.44 | 1.45 | Q4 |
| Revenue decomposition | avg_unit_price | money | 58.55 | 58.92 | 58.55 | Q4 |
| Revenue decomposition | aov | money | 73.94 | 84.94 | 84.90 | Q4 |
| Channel Search (Adwords) | sessions | sessions | 4,949 | 5,159 | 4,971.75 | Q5 |
| Channel Search (Adwords) | purchase_sessions | sessions | 1,485 | 1,548 | 1,491.5 | Q5 |
| Channel Search (Adwords) | conversion_rate | % | 30.01 | 30.01 | 30.00 | Q5 |
| Channel Email (Email) | sessions | sessions | 492 | 516 | 497 | Q5 |
| Channel Email (Email) | purchase_sessions | sessions | 196 | 206 | 198 | Q5 |
| Channel Email (Email) | conversion_rate | % | 39.84 | 39.92 | 39.84 | Q5 |
| Channel Facebook (Facebook) | sessions | sessions | 1,052 | 1,076 | 1,054.5 | Q5 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 263 | 269 | 263.62 | Q5 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q5 |
| Channel Organic (Organic) | sessions | sessions | 1,089 | 1,135 | 1,093.12 | Q5 |
| Channel Organic (Organic) | purchase_sessions | sessions | 381 | 397 | 382.38 | Q5 |
| Channel Organic (Organic) | conversion_rate | % | 34.99 | 34.98 | 34.98 | Q5 |
| Channel Display (YouTube) | sessions | sessions | 1,091 | 1,116 | 1,083.25 | Q5 |
| Channel Display (YouTube) | purchase_sessions | sessions | 131 | 134 | 130 | Q5 |
| Channel Display (YouTube) | conversion_rate | % | 12.01 | 12.01 | 12.00 | Q5 |
| Browser Chrome | sessions | sessions | 4,334 | 4,501 | 4,349.75 | Q6 |
| Browser Chrome | purchase_sessions | sessions | 1,227 | 1,278 | 1,232.75 | Q6 |
| Browser Chrome | conversion_rate | % | 28.31 | 28.39 | 28.34 | Q6 |
| Browser Firefox | sessions | sessions | 1,735 | 1,799 | 1,740 | Q6 |
| Browser Firefox | purchase_sessions | sessions | 491 | 511 | 493.38 | Q6 |
| Browser Firefox | conversion_rate | % | 28.30 | 28.40 | 28.35 | Q6 |
| Browser IE | sessions | sessions | 433 | 451 | 435.12 | Q6 |
| Browser IE | purchase_sessions | sessions | 122 | 128 | 123.25 | Q6 |
| Browser IE | conversion_rate | % | 28.18 | 28.38 | 28.32 | Q6 |
| Browser Other | sessions | sessions | 435 | 450 | 435 | Q6 |
| Browser Other | purchase_sessions | sessions | 123 | 127 | 123.25 | Q6 |
| Browser Other | conversion_rate | % | 28.28 | 28.22 | 28.33 | Q6 |
| Browser Safari | sessions | sessions | 1,736 | 1,801 | 1,739.75 | Q6 |
| Browser Safari | purchase_sessions | sessions | 493 | 510 | 492.88 | Q6 |
| Browser Safari | conversion_rate | % | 28.40 | 28.32 | 28.33 | Q6 |
