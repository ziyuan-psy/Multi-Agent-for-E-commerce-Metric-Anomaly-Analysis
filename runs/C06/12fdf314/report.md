# Single-agent investigation

Status: failed_checks

Why did Brazil's revenue rise compared with last week? Was it caused by a drop in the Google channel?

Brazilian revenue rose this week primarily due to a Facebook-driven spike in activity, not a drop in Google (Search). Current week revenue: 36253.23 vs last week: 31105.42; baseline 8-week mean: 6132.07. Facebook contributed the vast majority of the increase (contribution_share ~0.99); Google/Search showed only a small week-over-week change (about +0.4% vs baseline), insufficient to explain the total rise.

Tool calls: 3/15. Runtime: 181.19 seconds.

Checks / limitations:
- A channel traffic cause needs cited session and conversion evidence from events.

## Q2

| current_value | comparison_value | baseline_8p_mean |
| --- | --- | --- |
| 36253.22999999998 | 31105.41999999998 | 6132.066249999997 |

## Q3

| channel | current_rev | prev_rev | base_mean | change_rate | contribution_share |
| --- | --- | --- | --- | --- | --- |
| Facebook | 13134.119999999994 | 7726.809999999991 | 7598.823749999993 | 0.7284411945993622 | 0.9897007790459292 |
| Search | 13941.169999999993 | 14120.609999999993 | 13882.069999999992 | 0.004257290159176578 | 0.010566971197181139 |
| Organic | 4325.509999999998 | 4341.649999999998 | 4269.784999999998 | 0.013051008423140834 | 0.009963527410540088 |
| Display | 2130.3399999999997 | 2121.45 | 2137.97625 | -0.0035717188158663933 | -0.001365347441700152 |
| Email | 2722.0899999999992 | 2794.899999999999 | 2771.6762499999995 | -0.017890347041794763 | -0.00886593021194963 |
