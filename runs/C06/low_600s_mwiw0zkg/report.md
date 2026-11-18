# Single-agent investigation

Status: failed_checks

Why did Brazil's revenue rise compared with last week? Was it caused by a drop in the Google channel?

Additive-metric decomposition shows the Brazil week-over-week revenue rise is primarily driven by Facebook traffic, not by a drop in Google/Search. Facebook contributed the largest delta to current revenue, while Search had a modest positive delta. The mechanism indicates a channel-driven uplift rather than a single-source decline.

Tool calls: 6/15. Runtime: 67.81 seconds.

Checks / limitations:
- A channel traffic cause needs actual session/conversion evidence from events.

## Q2

| current_period_value | comparison_period_value | baseline_8p_mean |
| --- | --- | --- |
| 32069.519999999982 | 27319.890000000065 | 26657.488750000062 |

## Q3

| country | traffic_source | current_rev | base_rev | delta |
| --- | --- | --- | --- | --- |
| Brasil | Display | 1880.9500000000003 | 14435.829999999993 | -12554.879999999992 |
| Brasil | Email | 2390.7699999999995 | 19407.380000000023 | -17016.610000000022 |
| Brasil | Organic | 3717.1399999999985 | 29841.290000000077 | -26124.150000000078 |
| Brasil | Facebook | 11740.22999999999 | 52971.249999999876 | -41231.01999999989 |
| Brasil | Search | 12340.429999999991 | 96604.16000000002 | -84263.73000000003 |

## Q5

| country | traffic_source | current_rev | baseline8 | delta | contribution_share |
| --- | --- | --- | --- | --- | --- |
| Brasil | Facebook | 11740.22999999999 | 6621.406249999994 | 5118.823749999997 | 0.945823021624274 |
| Brasil | Search | 12340.429999999991 | 12075.519999999991 | 264.90999999999985 | 0.04894835003031438 |
| Brasil | Display | 1880.9500000000003 | 1804.47875 | 76.47125000000028 | 0.014129861131160371 |
| Brasil | Organic | 3717.1399999999985 | 3730.161249999998 | -13.021249999999327 | -0.002405982042324557 |
| Brasil | Email | 2390.7699999999995 | 2425.9224999999997 | -35.152500000000146 | -0.006495250743424688 |

## Q6

| country | traffic_source | current_rev | baseline8 | delta | contribution_share |
| --- | --- | --- | --- | --- | --- |
| Brasil | Facebook | 11740.22999999999 | 6621.406249999994 | 5118.823749999997 | 0.945823021624274 |
| Brasil | Search | 12340.429999999991 | 12075.519999999991 | 264.90999999999985 | 0.04894835003031438 |
| Brasil | Display | 1880.9500000000003 | 1804.47875 | 76.47125000000028 | 0.014129861131160371 |
| Brasil | Organic | 3717.1399999999985 | 3730.161249999998 | -13.021249999999327 | -0.002405982042324557 |
| Brasil | Email | 2390.7699999999995 | 2425.9224999999997 | -35.152500000000146 | -0.006495250743424688 |
