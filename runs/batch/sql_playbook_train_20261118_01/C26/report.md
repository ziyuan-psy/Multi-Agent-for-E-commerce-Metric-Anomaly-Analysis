# Fixed SQL playbook investigation

Status: completed

Why did menswear (Men) revenue decline compared with last week?

## Explanation

Outerwear & Coats's revenue was below its eight-week baseline. Outerwear & Coats's non-cancelled unit count remained near its eight-week baseline. Outerwear & Coats's average unit price was below its eight-week baseline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

Original question population: product department Men; all countries.

Category revenue and non-cancelled units are checked against the original department totals. Category average unit prices use revenue / units; their baseline is the mean of prior weekly prices. Revenue decomposition supports the mechanism and does not replace category localization.

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 53.43% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Department Men (all countries) | revenue | money | 88,585.88 | 98,638.66 | 97,027.50 | Q3 |
| Channel Facebook | revenue | money | 9,935.97 | 11,554.15 | 10,166.66 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 2.73 | N/A | N/A | Q3 |
| Channel Display | revenue | money | 4,789.47 | 4,775.08 | 5,293.86 | Q3 |
| Channel Display | contribution_to_baseline_change | % | 5.98 | N/A | N/A | Q3 |
| Channel Email | revenue | money | 6,830.27 | 8,427.83 | 8,052.19 | Q3 |
| Channel Email | contribution_to_baseline_change | % | 14.47 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 13,116.81 | 14,500.14 | 15,091.14 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 23.39 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 53,913.36 | 59,381.46 | 58,423.65 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 53.43 | N/A | N/A | Q3 |
| Category Outerwear & Coats | revenue | money | 6,930.10 | 16,088.30 | 15,591.67 | Q7 |
| Category Outerwear & Coats | units | count | 99 | 102 | 97.25 | Q7 |
| Category Outerwear & Coats | avg_unit_price | money | 70.00 | 157.73 | 160.34 | Q7 |
| Category Pants | revenue | money | 5,212.00 | 5,864.76 | 5,674.54 | Q7 |
| Category Pants | units | count | 117 | 129 | 124.5 | Q7 |
| Category Pants | avg_unit_price | money | 44.55 | 45.46 | 45.58 | Q7 |
| Category Tops & Tees | revenue | money | 4,102.26 | 4,655.37 | 4,432.20 | Q7 |
| Category Tops & Tees | units | count | 120 | 136 | 129.12 | Q7 |
| Category Tops & Tees | avg_unit_price | money | 34.19 | 34.23 | 34.33 | Q7 |
| Category Accessories | revenue | money | 5,703.16 | 5,795.71 | 6,013.14 | Q7 |
| Category Accessories | units | count | 102 | 101 | 99.25 | Q7 |
| Category Accessories | avg_unit_price | money | 55.91 | 57.38 | 60.60 | Q7 |
| Category Swim | revenue | money | 4,713.12 | 5,249.81 | 4,996.28 | Q7 |
| Category Swim | units | count | 104 | 110 | 108.75 | Q7 |
| Category Swim | avg_unit_price | money | 45.32 | 47.73 | 45.94 | Q7 |
| Category Sweaters | revenue | money | 7,775.63 | 7,696.72 | 7,874.84 | Q7 |
| Category Sweaters | units | count | 122 | 116 | 117.62 | Q7 |
| Category Sweaters | avg_unit_price | money | 63.73 | 66.35 | 66.94 | Q7 |
| Category Underwear | revenue | money | 3,576.67 | 3,735.44 | 3,671.24 | Q7 |
| Category Underwear | units | count | 126 | 130 | 129.25 | Q7 |
| Category Underwear | avg_unit_price | money | 28.39 | 28.73 | 28.41 | Q7 |
| Category Sleep & Lounge | revenue | money | 4,825.00 | 4,832.54 | 4,856.18 | Q7 |
| Category Sleep & Lounge | units | count | 116 | 112 | 112.12 | Q7 |
| Category Sleep & Lounge | avg_unit_price | money | 41.59 | 43.15 | 43.32 | Q7 |
| Category Socks | revenue | money | 1,612.22 | 1,633.16 | 1,554.00 | Q7 |
| Category Socks | units | count | 107 | 110 | 105 | Q7 |
| Category Socks | avg_unit_price | money | 15.07 | 14.85 | 14.80 | Q7 |
| Category Shorts | revenue | money | 5,824.26 | 5,525.49 | 5,680.34 | Q7 |
| Category Shorts | units | count | 117 | 112 | 114 | Q7 |
| Category Shorts | avg_unit_price | money | 49.78 | 49.33 | 49.83 | Q7 |
| Category Active | revenue | money | 3,910.30 | 4,070.77 | 3,731.90 | Q7 |
| Category Active | units | count | 89 | 95 | 88.5 | Q7 |
| Category Active | avg_unit_price | money | 43.94 | 42.85 | 42.16 | Q7 |
| Category Jeans | revenue | money | 15,670.87 | 14,759.97 | 15,305.54 | Q7 |
| Category Jeans | units | count | 135 | 132 | 133 | Q7 |
| Category Jeans | avg_unit_price | money | 116.08 | 111.82 | 115.04 | Q7 |
| Category Suits & Sport Coats | revenue | money | 10,859.41 | 11,360.47 | 10,479.23 | Q7 |
| Category Suits & Sport Coats | units | count | 89 | 90 | 88 | Q7 |
| Category Suits & Sport Coats | avg_unit_price | money | 122.02 | 126.23 | 118.96 | Q7 |
| Category Fashion Hoodies & Sweatshirts | revenue | money | 7,870.88 | 7,370.15 | 7,166.40 | Q7 |
| Category Fashion Hoodies & Sweatshirts | units | count | 123 | 118 | 116.62 | Q7 |
| Category Fashion Hoodies & Sweatshirts | avg_unit_price | money | 63.99 | 62.46 | 61.45 | Q7 |
| Revenue decomposition | orders | count | 1,081 | 1,120 | 1,081.25 | Q4 |
| Revenue decomposition | units | count | 1,566 | 1,593 | 1,563 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.45 | 1.42 | 1.45 | Q4 |
| Revenue decomposition | avg_unit_price | money | 56.57 | 61.92 | 62.08 | Q4 |
| Revenue decomposition | aov | money | 81.95 | 88.07 | 89.75 | Q4 |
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
