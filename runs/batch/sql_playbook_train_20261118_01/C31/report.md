# Fixed SQL playbook investigation

Status: completed

Why did the average order shipping time increase this week?

## Explanation

Houston TX's own average shipping time was above its eight-week baseline.



The observed data support this pattern; the underlying operational trigger is not established.

## Checked context and contribution

Shipping time uses shipped order items: seconds from item creation to item shipment / 86400, in days. Baselines average the eight complete prior weekly values; center counts and total shipping days are checked against the original overall population.

No documented calendar event matches the overall all countries scope and analysis periods; no calendar attribution is made.

## Verified numeric facts

Rates with unit % are displayed as percentages.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | avg_ship_days | days | 1.82 | 1.5 | 1.5 | Q3 |
| Overall question population | shipped_items | count | 3,133 | 3,241 | 3,146 | Q3 |
| Distribution center Charleston SC | avg_ship_days | days | 1.5 | 1.51 | 1.5 | Q4 |
| Distribution center Charleston SC | shipped_items | count | 234 | 255 | 253.62 | Q4 |
| Distribution center Chicago IL | avg_ship_days | days | 1.5 | 1.5 | 1.5 | Q4 |
| Distribution center Chicago IL | shipped_items | count | 390 | 421 | 404.25 | Q4 |
| Distribution center Houston TX | avg_ship_days | days | 4.5 | 1.49 | 1.5 | Q4 |
| Distribution center Houston TX | shipped_items | count | 335 | 350 | 320 | Q4 |
| Distribution center Los Angeles CA | avg_ship_days | days | 1.49 | 1.5 | 1.5 | Q4 |
| Distribution center Los Angeles CA | shipped_items | count | 359 | 377 | 370.38 | Q4 |
| Distribution center Memphis TN | avg_ship_days | days | 1.5 | 1.5 | 1.5 | Q4 |
| Distribution center Memphis TN | shipped_items | count | 468 | 440 | 460.12 | Q4 |
| Distribution center Mobile AL | avg_ship_days | days | 1.5 | 1.5 | 1.5 | Q4 |
| Distribution center Mobile AL | shipped_items | count | 317 | 350 | 347.88 | Q4 |
| Distribution center New Orleans LA | avg_ship_days | days | 1.49 | 1.5 | 1.5 | Q4 |
| Distribution center New Orleans LA | shipped_items | count | 216 | 228 | 210.88 | Q4 |
| Distribution center Philadelphia PA | avg_ship_days | days | 1.49 | 1.5 | 1.5 | Q4 |
| Distribution center Philadelphia PA | shipped_items | count | 291 | 291 | 281.5 | Q4 |
| Distribution center Port Authority of New York/New Jersey NY/NJ | avg_ship_days | days | 1.51 | 1.5 | 1.5 | Q4 |
| Distribution center Port Authority of New York/New Jersey NY/NJ | shipped_items | count | 312 | 310 | 302.62 | Q4 |
| Distribution center Savannah GA | avg_ship_days | days | 1.5 | 1.51 | 1.5 | Q4 |
| Distribution center Savannah GA | shipped_items | count | 211 | 219 | 194.75 | Q4 |
