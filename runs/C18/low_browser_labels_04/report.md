# Single-agent investigation

Status: failed_checks

US revenue is down this week. Did we lose traffic?

## Explanation

US revenue declined relative to the eight‑week baseline, but there is no evidence of a broad traffic drop. The observed weakness appears tied more to changes in how visitors convert than to a sustained loss of visits across the country.

Session evidence by browser shows visits broadly tracking the eightweek baseline with only modest deviations in several browsers. Conversions, however, show notable variation across browsers, indicating that the revenue downturn is more closely related to changes in conversion performance rather than a wholesale decrease in site visits.

Uncertainty remains around how much of the revenue decline is explained by conversion changes within channels versus small shifts in traffic volume by browser; a deeper channel-by-browser conversion analysis would help quantify the balance.

## Checked context and contribution

No documented calendar event matches the overall United States scope and analysis periods; no calendar attribution is made.

Search has the largest same-direction revenue contribution versus the eight-week mean: 61.72% of the overall change (Q2).

These channel changes describe ordinary variation; no anomaly driver is assigned.

## Verified numeric facts

Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.

| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Overall question population | revenue | money | 37,457.83 | 42,195.44 | 41,619.69 | Q2 |
| Channel Organic | revenue | money | 5,979.39 | 6,354.78 | 6,218.23 | Q2 |
| Channel Organic | contribution_to_baseline_change | % | 5.74 | N/A | N/A | Q2 |
| Channel Email | revenue | money | 3,474.55 | 3,717.64 | 3,733.42 | Q2 |
| Channel Email | contribution_to_baseline_change | % | 6.22 | N/A | N/A | Q2 |
| Channel Display | revenue | money | 1,655.33 | 2,129.19 | 2,102.07 | Q2 |
| Channel Display | contribution_to_baseline_change | % | 10.73 | N/A | N/A | Q2 |
| Channel Facebook | revenue | money | 3,917.76 | 4,627.74 | 4,566.49 | Q2 |
| Channel Facebook | contribution_to_baseline_change | % | 15.59 | N/A | N/A | Q2 |
| Channel Search | revenue | money | 22,430.80 | 25,366.09 | 24,999.48 | Q2 |
| Channel Search | contribution_to_baseline_change | % | 61.72 | N/A | N/A | Q2 |
| Channel Search (Adwords) | sessions | sessions | 1,107 | 1,130 | 1,113.5 | Q3 |
| Channel Search (Adwords) | purchase_sessions | sessions | 297 | 339 | 334 | Q3 |
| Channel Search (Adwords) | conversion_rate | % | 26.83 | 30.00 | 30.00 | Q3 |
| Channel Email (Email) | sessions | sessions | 125 | 127 | 125.25 | Q3 |
| Channel Email (Email) | purchase_sessions | sessions | 45 | 51 | 50.12 | Q3 |
| Channel Email (Email) | conversion_rate | % | 36.00 | 40.16 | 40.02 | Q3 |
| Channel Facebook (Facebook) | sessions | sessions | 244 | 248 | 244 | Q3 |
| Channel Facebook (Facebook) | purchase_sessions | sessions | 54 | 62 | 61 | Q3 |
| Channel Facebook (Facebook) | conversion_rate | % | 22.13 | 25.00 | 25.00 | Q3 |
| Channel Organic (Organic) | sessions | sessions | 234 | 240 | 238.12 | Q3 |
| Channel Organic (Organic) | purchase_sessions | sessions | 75 | 84 | 83.38 | Q3 |
| Channel Organic (Organic) | conversion_rate | % | 32.05 | 35.00 | 35.01 | Q3 |
| Channel Display (YouTube) | sessions | sessions | 233 | 233 | 231 | Q3 |
| Channel Display (YouTube) | purchase_sessions | sessions | 25 | 28 | 27.75 | Q3 |
| Channel Display (YouTube) | conversion_rate | % | 10.73 | 12.02 | 12.01 | Q3 |
| Browser Chrome | sessions | sessions | 970 | 987 | 975.75 | Q4 |
| Browser Chrome | purchase_sessions | sessions | 219 | 281 | 277.88 | Q4 |
| Browser Chrome | conversion_rate | % | 22.58 | 28.47 | 28.48 | Q4 |
| Browser Firefox | sessions | sessions | 391 | 395 | 390.12 | Q4 |
| Browser Firefox | purchase_sessions | sessions | 112 | 113 | 111.25 | Q4 |
| Browser Firefox | conversion_rate | % | 28.64 | 28.61 | 28.52 | Q4 |
| Browser IE | sessions | sessions | 96 | 101 | 97.88 | Q4 |
| Browser IE | purchase_sessions | sessions | 26 | 29 | 28 | Q4 |
| Browser IE | conversion_rate | % | 27.08 | 28.71 | 28.60 | Q4 |
| Browser Other | sessions | sessions | 98 | 99 | 97.38 | Q4 |
| Browser Other | purchase_sessions | sessions | 28 | 28 | 27.62 | Q4 |
| Browser Other | conversion_rate | % | 28.57 | 28.28 | 28.37 | Q4 |
| Browser Safari | sessions | sessions | 388 | 396 | 390.75 | Q4 |
| Browser Safari | purchase_sessions | sessions | 111 | 113 | 111.5 | Q4 |
| Browser Safari | conversion_rate | % | 28.61 | 28.54 | 28.53 | Q4 |

Checks / limitations:
- anomaly_exists must use the 5% change versus the eight-week baseline.
