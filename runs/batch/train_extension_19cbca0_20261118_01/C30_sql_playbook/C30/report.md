# Fixed SQL playbook investigation

Status: completed

Why did womenswear (Women) revenue drop this week?

## Explanation

Jeans's revenue was below its eight-week baseline. Jeans's non-cancelled unit count remained near its eight-week baseline. Jeans's average unit price was below its eight-week baseline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

Original question population: product department Women; all countries.

Category revenue and non-cancelled units are checked against the original department totals. Category average unit prices use revenue / units; their baseline is the mean of prior weekly prices. Revenue decomposition supports the mechanism and does not replace category localization.

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 72.90% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Department Women (all countries) | revenue | money | 78,947.19 | 92,306.61 | 87,189.55 | Q3 |
| Channel Display | revenue | money | 4,571.51 | 5,233.69 | 4,417.02 | Q3 |
| Channel Display | contribution_to_baseline_change | % | -1.87 | N/A | N/A | Q3 |
| Channel Email | revenue | money | 6,813.01 | 6,824.50 | 6,672.36 | Q3 |
| Channel Email | contribution_to_baseline_change | % | -1.71 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 12,746.00 | 15,370.52 | 13,478.53 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 8.89 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 7,833.56 | 8,399.07 | 9,629.63 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 21.79 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 46,983.11 | 56,478.83 | 52,992.01 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 72.90 | N/A | N/A | Q3 |
| Category Jeans | revenue | money | 1,876.08 | 9,670.62 | 8,999.26 | Q7 |
| Category Jeans | units | count | 89 | 89 | 85.88 | Q7 |
| Category Jeans | avg_unit_price | money | 21.08 | 108.66 | 104.80 | Q7 |
| Category Intimates | revenue | money | 7,950.81 | 9,105.04 | 8,607.40 | Q7 |
| Category Intimates | units | count | 226 | 248 | 234 | Q7 |
| Category Intimates | avg_unit_price | money | 35.18 | 36.71 | 36.79 | Q7 |
| Category Jumpsuits & Rompers | revenue | money | 300.43 | 759.05 | 639.28 | Q7 |
| Category Jumpsuits & Rompers | units | count | 12 | 15 | 15.62 | Q7 |
| Category Jumpsuits & Rompers | avg_unit_price | money | 25.04 | 50.60 | 40.99 | Q7 |
| Category Sleep & Lounge | revenue | money | 6,006.54 | 6,546.33 | 6,304.18 | Q7 |
| Category Sleep & Lounge | units | count | 83 | 89 | 84.88 | Q7 |
| Category Sleep & Lounge | avg_unit_price | money | 72.37 | 73.55 | 74.30 | Q7 |
| Category Swim | revenue | money | 5,351.58 | 5,777.68 | 5,563.31 | Q7 |
| Category Swim | units | count | 84 | 89 | 84.88 | Q7 |
| Category Swim | avg_unit_price | money | 63.71 | 64.92 | 65.62 | Q7 |
| Category Outerwear & Coats | revenue | money | 6,278.01 | 6,652.69 | 6,465.05 | Q7 |
| Category Outerwear & Coats | units | count | 58 | 60 | 58.38 | Q7 |
| Category Outerwear & Coats | avg_unit_price | money | 108.24 | 110.88 | 110.80 | Q7 |
| Category Pants & Capris | revenue | money | 2,504.92 | 2,514.43 | 2,647.06 | Q7 |
| Category Pants & Capris | units | count | 59 | 61 | 62.38 | Q7 |
| Category Pants & Capris | avg_unit_price | money | 42.46 | 41.22 | 42.44 | Q7 |
| Category Maternity | revenue | money | 3,806.37 | 4,173.85 | 3,923.48 | Q7 |
| Category Maternity | units | count | 84 | 90 | 87 | Q7 |
| Category Maternity | avg_unit_price | money | 45.31 | 46.38 | 45.08 | Q7 |
| Category Fashion Hoodies & Sweatshirts | revenue | money | 3,549.12 | 3,767.80 | 3,660.61 | Q7 |
| Category Fashion Hoodies & Sweatshirts | units | count | 82 | 93 | 88.75 | Q7 |
| Category Fashion Hoodies & Sweatshirts | avg_unit_price | money | 43.28 | 40.51 | 41.25 | Q7 |
| Category Leggings | revenue | money | 2,743.09 | 2,842.49 | 2,850.72 | Q7 |
| Category Leggings | units | count | 54 | 61 | 56.88 | Q7 |
| Category Leggings | avg_unit_price | money | 50.80 | 46.60 | 50.20 | Q7 |
| Category Shorts | revenue | money | 2,836.23 | 2,915.40 | 2,921.39 | Q7 |
| Category Shorts | units | count | 80 | 81 | 82.75 | Q7 |
| Category Shorts | avg_unit_price | money | 35.45 | 35.99 | 35.33 | Q7 |
| Category Skirts | revenue | money | 1,384.84 | 1,548.45 | 1,440.18 | Q7 |
| Category Skirts | units | count | 36 | 37 | 34.5 | Q7 |
| Category Skirts | avg_unit_price | money | 38.47 | 41.85 | 41.71 | Q7 |
| Category Socks & Hosiery | revenue | money | 1,301.33 | 1,397.89 | 1,327.39 | Q7 |
| Category Socks & Hosiery | units | count | 67 | 70 | 67.38 | Q7 |
| Category Socks & Hosiery | avg_unit_price | money | 19.42 | 19.97 | 19.69 | Q7 |
| Category Clothing Sets | revenue | money | 402.00 | 405.97 | 414.51 | Q7 |
| Category Clothing Sets | units | count | 4 | 5 | 4.38 | Q7 |
| Category Clothing Sets | avg_unit_price | money | 100.50 | 81.19 | 94.92 | Q7 |
| Category Sweaters | revenue | money | 4,890.98 | 5,438.10 | 4,884.77 | Q7 |
| Category Sweaters | units | count | 75 | 81 | 73.75 | Q7 |
| Category Sweaters | avg_unit_price | money | 65.21 | 67.14 | 66.21 | Q7 |
| Category Active | revenue | money | 5,901.05 | 6,809.55 | 5,845.31 | Q7 |
| Category Active | units | count | 68 | 69 | 66.62 | Q7 |
| Category Active | avg_unit_price | money | 86.78 | 98.69 | 87.47 | Q7 |
| Category Dresses | revenue | money | 4,702.21 | 4,932.77 | 4,615.99 | Q7 |
| Category Dresses | units | count | 95 | 96 | 92.88 | Q7 |
| Category Dresses | avg_unit_price | money | 49.50 | 51.38 | 49.73 | Q7 |
| Category Suits | revenue | money | 2,141.61 | 2,582.24 | 2,028.92 | Q7 |
| Category Suits | units | count | 20 | 23 | 18.75 | Q7 |
| Category Suits | avg_unit_price | money | 107.08 | 112.27 | 108.23 | Q7 |
| Category Plus | revenue | money | 2,690.92 | 2,740.31 | 2,567.09 | Q7 |
| Category Plus | units | count | 77 | 78 | 72.75 | Q7 |
| Category Plus | avg_unit_price | money | 34.95 | 35.13 | 35.27 | Q7 |
| Category Accessories | revenue | money | 2,454.66 | 2,137.97 | 2,177.59 | Q7 |
| Category Accessories | units | count | 76 | 79 | 75.5 | Q7 |
| Category Accessories | avg_unit_price | money | 32.30 | 27.06 | 28.85 | Q7 |
| Category Blazers & Jackets | revenue | money | 6,903.20 | 6,908.26 | 6,619.13 | Q7 |
| Category Blazers & Jackets | units | count | 55 | 53 | 55.5 | Q7 |
| Category Blazers & Jackets | avg_unit_price | money | 125.51 | 130.34 | 119.33 | Q7 |
| Category Tops & Tees | revenue | money | 2,971.21 | 2,679.72 | 2,686.94 | Q7 |
| Category Tops & Tees | units | count | 83 | 81 | 79.62 | Q7 |
| Category Tops & Tees | avg_unit_price | money | 35.80 | 33.08 | 33.74 | Q7 |
| Revenue decomposition | orders | count | 1,080 | 1,128 | 1,088.62 | Q4 |
| Revenue decomposition | units | count | 1,567 | 1,648 | 1,583 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.45 | 1.46 | 1.45 | Q4 |
| Revenue decomposition | avg_unit_price | money | 50.38 | 56.01 | 55.07 | Q4 |
| Revenue decomposition | aov | money | 73.10 | 81.83 | 80.08 | Q4 |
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
