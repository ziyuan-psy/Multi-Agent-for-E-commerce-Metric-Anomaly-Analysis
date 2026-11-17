# Single-agent investigation

Status: completed

Why did Germany's revenue fall this week even though the order count looks about the same?

## Explanation

Germany’s revenue fell this week even though orders were about the same because the average basket size declined. The available evidence points to a smaller units_per_order component driving the drop, with orders remaining near their baseline. There is no indication from session volume or conversion behavior of a traffic or conversion problem causing the revenue decline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

No documented calendar event matches the overall Germany scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 52.23% of the overall change (Q2).

Revenue = orders × units per order × average unit price is verified per week (Q4). Baseline facts average weekly values; factor-change references use ratios of eight-week totals to preserve the multiplicative identity.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 6,154.99 | 7,755.06 | 7,656.36 | Q2 |
| Channel Email | revenue | money | 501.08 | 680.06 | 604.82 | Q2 |
| Channel Email | contribution_to_baseline_change | % | 6.91 | N/A | N/A | Q2 |
| Channel Display | revenue | money | 258.44 | 259.55 | 372.29 | Q2 |
| Channel Display | contribution_to_baseline_change | % | 7.58 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 501.31 | 679.39 | 750.90 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | 16.62 | N/A | N/A | Q2 |
| Channel Organic | revenue | money | 900.72 | 1,190.44 | 1,150.73 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | 16.65 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 3,993.44 | 4,945.62 | 4,777.62 | Q2 |
| Channel Search | contribution_to_baseline_change | % | 52.23 | N/A | N/A | Q2 |
| Revenue decomposition | orders | count | 91 | 91 | 90.12 | Q4 |
| Revenue decomposition | units | count | 103 | 129 | 129.62 | Q4 |
| Revenue decomposition | units_per_order | decimal | 1.13 | 1.42 | 1.44 | Q4 |
| Revenue decomposition | avg_unit_price | money | 59.76 | 60.12 | 59.08 | Q4 |
| Revenue decomposition | aov | money | 67.64 | 85.22 | 84.95 | Q4 |
| Channel Search (Adwords) | sessions | sessions | 213 | 217 | 212.88 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 64 | 65 | 63.88 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 30.05 | 29.95 | 30.01 | Q3 |
| Channel Email (Email) | sessions | sessions | 20 | 20 | 20 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 8 | 8 | 8 | Q3 |
| Channel Email (Email) | conversion_rate | % | 40.00 | 40.00 | 40.00 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 40 | 40 | 40.5 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 10 | 10 | 10.12 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 25.00 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 46 | 46 | 44.12 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 16 | 16 | 15.38 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 34.78 | 34.78 | 34.85 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 42 | 42 | 42 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 5 | 5 | 5 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 11.90 | 11.90 | 11.90 | Q3 |
