# Fixed SQL playbook investigation

Status: completed

Why did Germany's revenue fall this week even though the order count looks about the same?

## Explanation

The fixed SQL rules found a change outside the expected baseline range.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall Germany scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 52.23% of the overall change (Q3).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 6,154.99 | 7,755.06 | 7,656.36 | Q3 |
| Channel Email | revenue | money | 501.08 | 680.06 | 604.82 | Q3 |
| Channel Email | contribution_to_baseline_change | % | 6.91 | N/A | N/A | Q3 |
| Channel Display | revenue | money | 258.44 | 259.55 | 372.29 | Q3 |
| Channel Display | contribution_to_baseline_change | % | 7.58 | N/A | N/A | Q3 |
| Channel Facebook | revenue | money | 501.31 | 679.39 | 750.90 | Q3 |
| Channel Facebook | contribution_to_baseline_change | % | 16.62 | N/A | N/A | Q3 |
| Channel Organic | revenue | money | 900.72 | 1,190.44 | 1,150.73 | Q3 |
| Channel Organic | contribution_to_baseline_change | % | 16.65 | N/A | N/A | Q3 |
| Channel Search | revenue | money | 3,993.44 | 4,945.62 | 4,777.62 | Q3 |
| Channel Search | contribution_to_baseline_change | % | 52.23 | N/A | N/A | Q3 |
| Revenue decomposition | orders | count | 91 | 91 | 90.12 | Q4 |
| Revenue decomposition | units | count | 103 | 129 | 129.62 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.13 | 1.42 | 1.44 | Q4 |
| Revenue decomposition | avg_unit_price | money | 59.76 | 60.12 | 59.08 | Q4 |
| Revenue decomposition | aov | money | 67.64 | 85.22 | 84.95 | Q4 |
| Channel Search (Adwords) | sessions | sessions | 213 | 217 | 212.88 | Q5 |
| Channel Search (Adwords) | purchase_sessions | sessions | 64 | 65 | 63.88 | Q5 |
| Channel Search (Adwords) | conversion_rate | % | 30.05 | 29.95 | 30.01 | Q5 |
| Channel Email (Email) | sessions | sessions | 20 | 20 | 20 | Q5 |
| Channel Email (Email) | purchase_sessions | sessions | 8 | 8 | 8 | Q5 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.00 | 40.00 | Q5 |
| Channel Facebook (Facebook) | sessions | sessions | 40 | 40 | 40.5 | Q5 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 10 | 10 | 10.12 | Q5 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q5 |
| Channel Organic (Organic) | sessions | sessions | 46 | 46 | 44.12 | Q5 |
| Channel Organic (Organic) | purchase_sessions | sessions | 16 | 16 | 15.38 | Q5 |
| Channel Organic (Organic) | conversion_rate | % | 34.78 | 34.78 | 34.85 | Q5 |
| Channel Display (YouTube) | sessions | sessions | 42 | 42 | 42 | Q5 |
| Channel Display (YouTube) | purchase_sessions | sessions | 5 | 5 | 5 | Q5 |
| Channel Display (YouTube) | conversion_rate | % | 11.90 | 11.90 | 11.90 | Q5 |
| Browser Chrome | sessions | sessions | 179 | 184 | 180.12 | Q6 |
| Browser Chrome | purchase_sessions | sessions | 51 | 52 | 51.38 | Q6 |
| Browser Chrome | conversion_rate | % | 28.49 | 28.26 | 28.52 | Q6 |
| Browser Firefox | sessions | sessions | 73 | 73 | 71.75 | Q6 |
| Browser Firefox | purchase_sessions | sessions | 21 | 20 | 20.25 | Q6 |
| Browser Firefox | conversion_rate | % | 28.77 | 27.40 | 28.23 | Q6 |
| Browser IE | sessions | sessions | 19 | 19 | 18.12 | Q6 |
| Browser IE | purchase_sessions | sessions | 5 | 6 | 5 | Q6 |
| Browser IE | conversion_rate | % | 26.32 | 31.58 | 27.50 | Q6 |
| Browser Other | sessions | sessions | 18 | 16 | 17.88 | Q6 |
| Browser Other | purchase_sessions | sessions | 6 | 5 | 5.38 | Q6 |
| Browser Other | conversion_rate | % | 33.33 | 31.25 | 30.06 | Q6 |
| Browser Safari | sessions | sessions | 72 | 73 | 71.62 | Q6 |
| Browser Safari | purchase_sessions | sessions | 20 | 21 | 20.38 | Q6 |
| Browser Safari | conversion_rate | % | 27.78 | 28.77 | 28.44 | Q6 |
