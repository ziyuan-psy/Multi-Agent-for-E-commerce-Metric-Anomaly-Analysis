# Failure analysis

Every case without full acceptance is retained. These are post-run observations; no solver was changed or rerun.

## Fixed SQL

| Failure class | Cases |
| --- | --- |
| root cause/driver mismatch | 1 |
| stopped/other | 3 |
| unsupported question/mechanism | 10 |
| wrong target metric | 1 |

### C03: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

Why did the women's department return rate go up this week?

Parsed target: `None`. Gold scope: `{'department': 'Women'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: This minimal playbook supports department scope for revenue only.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C03/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C03/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C03/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C03/events.json)

### C05: stopped/other

Status: `stopped`; detection: `U+`; gold fields: None/9.

Returns went up this week. Is Brazil behind the higher return rate?

Parsed target: `None`. Gold scope: `all`.

Gold mismatches: none recorded / unavailable.

- ValueError: The public question does not identify a supported dictionary metric.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C05/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C05/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C05/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C05/events.json)

### C09: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

Total revenue grew strongly this week. Is China the reason?

Parsed target: `None`. Gold scope: `all`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C09/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C09/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C09/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C09/events.json)

### C12: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

Brazil's revenue fell this week. Is it because conversion got worse?

Parsed target: `None`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C12/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C12/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C12/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C12/events.json)

### C15: stopped/other

Status: `stopped`; detection: `U+`; gold fields: None/9.

Why did the UK's order count fall this week?

Parsed target: `None`. Gold scope: `{'country': 'United Kingdom'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: Anomalous order-count attribution is outside this minimal playbook.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C15/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C15/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C15/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C15/events.json)

### C19: stopped/other

Status: `stopped`; detection: `U+`; gold fields: None/9.

Why did Brazil's order count fall this week?

Parsed target: `None`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: Anomalous order-count attribution is outside this minimal playbook.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C19/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C19/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C19/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C19/events.json)

### C22: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

Why did the average order value in the US drop this week?

Parsed target: `None`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: Fixed attribution is not implemented for metric 'aov'.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C22/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C22/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C22/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C22/events.json)

### C25: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

What explains the decline in Brazil's revenue this week?

Parsed target: `None`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C25/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C25/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C25/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C25/events.json)

### C29: root cause/driver mismatch

Status: `completed`; detection: `TP`; gold fields: 7/9.

Why did US revenue fall this week?

Parsed target: `{'metric': 'revenue', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: main_driver.dimension, main_driver.value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| main_driver.dimension | revenue_decomposition | category |
| main_driver.value | avg_unit_price | Outerwear & Coats |

[Console](../../runs/final_holdout_20261130/sql_playbook/C29/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C29/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C29/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C29/events.json)

### C33: wrong target metric

Status: `completed`; detection: `FN`; gold fields: 1/9.

Why are US orders taking longer to ship this week?

Parsed target: `{'metric': 'orders', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: metric, anomaly_exists, baseline_8p_mean, comparison_period_value, current_period_value, root_cause_type, main_driver.dimension, main_driver.value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| metric | orders | avg_ship_days |
| anomaly_exists | False | True |
| baseline_8p_mean | 489.75 | 1.501836 |
| comparison_period_value | 496 | 1.501418 |
| current_period_value | 488 | 1.7583 |
| root_cause_type | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | None | distribution_center |
| main_driver.value | None | Chicago IL |

[Console](../../runs/final_holdout_20261130/sql_playbook/C33/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C33/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C33/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C33/events.json)

### C35: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

Why did China's average delivery time increase this week?

Parsed target: `None`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: Fixed attribution is not implemented for metric 'avg_delivery_days'.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C35/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C35/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C35/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C35/events.json)

### C39: unsupported question/mechanism

Status: `stopped`; detection: `U+`; gold fields: None/9.

Is the cancellation rate abnormal this week? If so, where is it coming from?

Parsed target: `None`. Gold scope: `all`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C39/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C39/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C39/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C39/events.json)

### C49: unsupported question/mechanism

Status: `stopped`; detection: `U-`; gold fields: None/9.

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Parsed target: `None`. Gold scope: `all`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C49/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C49/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C49/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C49/events.json)

### C52: unsupported question/mechanism

Status: `stopped`; detection: `U-`; gold fields: None/9.

China's revenue dropped sharply versus last week. What went wrong?

Parsed target: `None`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C52/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C52/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C52/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C52/events.json)

### C55: unsupported question/mechanism

Status: `stopped`; detection: `U-`; gold fields: None/9.

Units sold in China fell versus last week. Is Chinese demand slumping?

Parsed target: `None`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/sql_playbook/C55/console.log) · [Result](../../runs/final_holdout_20261130/sql_playbook/C55/result.json) · [SQL evidence](../../runs/final_holdout_20261130/sql_playbook/C55/queries.json) · [Events](../../runs/final_holdout_20261130/sql_playbook/C55/events.json)

## Single agent

| Failure class | Cases |
| --- | --- |
| KPI/population mismatch | 2 |
| root cause/driver mismatch | 4 |
| unresolved validation/verifier checks | 7 |
| wrong target metric | 1 |

### C03: KPI/population mismatch

Status: `completed`; detection: `TP`; gold fields: 8/9.

Why did the women's department return rate go up this week?

Parsed target: `{'metric': 'return_rate', 'country': None, 'department': 'Women'}`. Gold scope: `{'department': 'Women'}`.

Gold mismatches: current_period_value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| current_period_value | 0.08873284391956592 | 0.096362 |

[Console](../../runs/final_holdout_20261130/single_agent/C03/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C03/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C03/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C03/events.json)

### C05: root cause/driver mismatch

Status: `completed`; detection: `FN`; gold fields: 4/9.

Returns went up this week. Is Brazil behind the higher return rate?

Parsed target: `{'metric': 'return_rate', 'country': 'Brasil', 'department': None}`. Gold scope: `all`.

Gold mismatches: anomaly_exists, current_period_value, root_cause_type, main_driver.dimension, main_driver.value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| anomaly_exists | False | True |
| current_period_value | 0.08207343412526998 | 0.091605 |
| root_cause_type | no_anomaly | category_return_spike |
| main_driver.dimension | None | category |
| main_driver.value | None | Outerwear & Coats |

[Console](../../runs/final_holdout_20261130/single_agent/C05/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C05/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C05/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C05/events.json)

### C09: KPI/population mismatch

Status: `completed`; detection: `TP`; gold fields: 6/9.

Total revenue grew strongly this week. Is China the reason?

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`. Gold scope: `all`.

Gold mismatches: baseline_8p_mean, comparison_period_value, current_period_value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| baseline_8p_mean | 62682.32125000001 | 184217.05 |
| comparison_period_value | 67689.88999999996 | 190945.27 |
| current_period_value | 67862.05999999997 | 202827.04 |

[Console](../../runs/final_holdout_20261130/single_agent/C09/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C09/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C09/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C09/events.json)

### C12: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 8/9.

Brazil's revenue fell this week. Is it because conversion got worse?

Parsed target: `{'metric': 'revenue', 'country': 'Brasil', 'department': None}`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: hypothesis_check.verdict.

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| hypothesis_check.verdict | supported | rejected |

[Console](../../runs/final_holdout_20261130/single_agent/C12/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C12/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C12/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C12/events.json)

### C15: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 7/9.

Why did the UK's order count fall this week?

Parsed target: `{'metric': 'orders', 'country': 'United Kingdom', 'department': None}`. Gold scope: `{'country': 'United Kingdom'}`.

Gold mismatches: main_driver.dimension, main_driver.value.

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='unknown', with week_start; country totals are insufficient.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| main_driver.dimension | session_source | traffic_source |
| main_driver.value | unknown | Search |

[Console](../../runs/final_holdout_20261130/single_agent/C15/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C15/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C15/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C15/events.json)

### C19: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 6/9.

Why did Brazil's order count fall this week?

Parsed target: `{'metric': 'orders', 'country': 'Brasil', 'department': None}`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: root_cause_type, main_driver.dimension, main_driver.value.

- An anomaly report needs a main driver supported by a dimension breakdown; continue investigating.
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source=None, with week_start; country totals are insufficient.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop |
| main_driver.dimension | None | browser |
| main_driver.value | None | Safari |

[Console](../../runs/final_holdout_20261130/single_agent/C19/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C19/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C19/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C19/events.json)

### C22: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: None/9.

Why did the average order value in the US drop this week?

Parsed target: `{'metric': 'aov', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: none recorded / unavailable.

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/single_agent/C22/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C22/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C22/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C22/events.json)

### C25: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 5/9.

What explains the decline in Brazil's revenue this week?

Parsed target: `{'metric': 'revenue', 'country': 'Brasil', 'department': None}`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: root_cause_type, main_driver.dimension, main_driver.value, hypothesis_check.verdict.

- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | funnel_conversion_drop | aov_drop_basket_size |
| main_driver.dimension | browser | revenue_decomposition |
| main_driver.value | unknown | units_per_order |
| hypothesis_check.verdict | supported | None |

[Console](../../runs/final_holdout_20261130/single_agent/C25/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C25/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C25/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C25/events.json)

### C29: root cause/driver mismatch

Status: `completed`; detection: `TP`; gold fields: 6/9.

Why did US revenue fall this week?

Parsed target: `{'metric': 'revenue', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: root_cause_type, main_driver.dimension, main_driver.value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | funnel_conversion_drop | price_drop |
| main_driver.dimension | browser | category |
| main_driver.value | IE | Outerwear & Coats |

[Console](../../runs/final_holdout_20261130/single_agent/C29/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C29/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C29/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C29/events.json)

### C33: wrong target metric

Status: `completed`; detection: `FN`; gold fields: 1/9.

Why are US orders taking longer to ship this week?

Parsed target: `{'metric': 'orders', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: metric, anomaly_exists, baseline_8p_mean, comparison_period_value, current_period_value, root_cause_type, main_driver.dimension, main_driver.value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| metric | orders | avg_ship_days |
| anomaly_exists | False | True |
| baseline_8p_mean | 489.75 | 1.501836 |
| comparison_period_value | 496 | 1.501418 |
| current_period_value | 488 | 1.7583 |
| root_cause_type | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | None | distribution_center |
| main_driver.value | None | Chicago IL |

[Console](../../runs/final_holdout_20261130/single_agent/C33/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C33/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C33/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C33/events.json)

### C35: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: None/9.

Why did China's average delivery time increase this week?

Parsed target: `{'metric': 'avg_delivery_days', 'country': 'China', 'department': None}`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/single_agent/C35/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C35/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C35/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C35/events.json)

### C49: root cause/driver mismatch

Status: `completed`; detection: `FP`; gold fields: 1/9.

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Parsed target: `{'metric': 'return_rate', 'country': 'Belgium', 'department': None}`. Gold scope: `all`.

Gold mismatches: anomaly_exists, baseline_8p_mean, comparison_period_value, current_period_value, root_cause_type, main_driver.dimension, main_driver.value, hypothesis_check.verdict.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| anomaly_exists | True | False |
| baseline_8p_mean | 0.1014697626539732 | 0.082226 |
| comparison_period_value | 0.08571428571428572 | 0.078371 |
| current_period_value | 0.3333333333333333 | 0.084583 |
| root_cause_type | category_return_spike | no_anomaly |
| main_driver.dimension | category | None |
| main_driver.value | Shorts | None |
| hypothesis_check.verdict | supported | None |

[Console](../../runs/final_holdout_20261130/single_agent/C49/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C49/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C49/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C49/events.json)

### C52: root cause/driver mismatch

Status: `completed`; detection: `TN`; gold fields: 7/9.

China's revenue dropped sharply versus last week. What went wrong?

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`. Gold scope: `{'country': 'China'}`.

Gold mismatches: root_cause_type, hypothesis_check.verdict.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | no_anomaly | no_anomaly_calendar_effect |
| hypothesis_check.verdict | supported | None |

[Console](../../runs/final_holdout_20261130/single_agent/C52/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C52/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C52/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C52/events.json)

### C55: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U-`; gold fields: None/9.

Units sold in China fell versus last week. Is Chinese demand slumping?

Parsed target: `{'metric': 'units', 'country': 'China', 'department': None}`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/single_agent/C55/console.log) · [Result](../../runs/final_holdout_20261130/single_agent/C55/result.json) · [SQL evidence](../../runs/final_holdout_20261130/single_agent/C55/queries.json) · [Events](../../runs/final_holdout_20261130/single_agent/C55/events.json)

## Two agents

| Failure class | Cases |
| --- | --- |
| KPI/population mismatch | 1 |
| completed with gold mismatch | 1 |
| root cause/driver mismatch | 1 |
| unresolved validation/verifier checks | 11 |

### C03: KPI/population mismatch

Status: `completed`; detection: `TP`; gold fields: 8/9.

Why did the women's department return rate go up this week?

Parsed target: `{'metric': 'return_rate', 'country': None, 'department': 'Women'}`. Gold scope: `{'department': 'Women'}`.

Gold mismatches: current_period_value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| current_period_value | 0.08873284391956592 | 0.096362 |

[Console](../../runs/final_holdout_20261130/multi_agent/C03/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C03/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C03/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C03/events.json)

### C05: root cause/driver mismatch

Status: `completed`; detection: `FN`; gold fields: 4/9.

Returns went up this week. Is Brazil behind the higher return rate?

Parsed target: `{'metric': 'return_rate', 'country': 'Brasil', 'department': None}`. Gold scope: `all`.

Gold mismatches: anomaly_exists, current_period_value, root_cause_type, main_driver.dimension, main_driver.value.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| anomaly_exists | False | True |
| current_period_value | 0.08207343412526998 | 0.091605 |
| root_cause_type | no_anomaly | category_return_spike |
| main_driver.dimension | None | category |
| main_driver.value | None | Outerwear & Coats |

[Console](../../runs/final_holdout_20261130/multi_agent/C05/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C05/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C05/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C05/events.json)

### C09: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 2/9.

Total revenue grew strongly this week. Is China the reason?

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`. Gold scope: `all`.

Gold mismatches: baseline_8p_mean, comparison_period_value, current_period_value, root_cause_type, main_driver.dimension, main_driver.value, hypothesis_check.verdict.

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- An anomalous metric cannot use a no_anomaly label. Select a mechanism supported by the observed session/conversion changes.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| baseline_8p_mean | 62682.32125000001 | 184217.05 |
| comparison_period_value | 67689.88999999996 | 190945.27 |
| current_period_value | 67862.05999999997 | 202827.04 |
| root_cause_type | no_anomaly | channel_traffic_spike |
| main_driver.dimension | country | traffic_source |
| main_driver.value | China | Display |
| hypothesis_check.verdict | supported | rejected |

[Console](../../runs/final_holdout_20261130/multi_agent/C09/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C09/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C09/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C09/events.json)

### C15: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 7/9.

Why did the UK's order count fall this week?

Parsed target: `{'metric': 'orders', 'country': 'United Kingdom', 'department': None}`. Gold scope: `{'country': 'United Kingdom'}`.

Gold mismatches: main_driver.dimension, main_driver.value.

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level evidence to distinguish traffic vs. conversion. The recorded results do not include get_sessions(country) for United Kingdom; you need session-level data (sessions, purchase_sessions, conversion_rate) by week to support the proposed mechanism.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| main_driver.dimension | session_source | traffic_source |
| main_driver.value | None | Search |

[Console](../../runs/final_holdout_20261130/multi_agent/C15/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C15/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C15/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C15/events.json)

### C19: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 6/9.

Why did Brazil's order count fall this week?

Parsed target: `{'metric': 'orders', 'country': 'Brasil', 'department': None}`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: root_cause_type, main_driver.dimension, main_driver.value.

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level traffic evidence to confirm channel-traffic drop (requires get_sessions for Brasil). The recorded results include get_orders but the corresponding get_sessions data is not available due to the failure/absence of a successful get_sessions query.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | channel_traffic_drop | funnel_conversion_drop |
| main_driver.dimension | session_source | browser |
| main_driver.value | None | Safari |

[Console](../../runs/final_holdout_20261130/multi_agent/C19/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C19/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C19/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C19/events.json)

### C22: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: None/9.

Why did the average order value in the US drop this week?

Parsed target: `{'metric': 'aov', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: none recorded / unavailable.

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/multi_agent/C22/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C22/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C22/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C22/events.json)

### C25: completed with gold mismatch

Status: `completed`; detection: `TP`; gold fields: 8/9.

What explains the decline in Brazil's revenue this week?

Parsed target: `{'metric': 'revenue', 'country': 'Brasil', 'department': None}`. Gold scope: `{'country': 'Brasil'}`.

Gold mismatches: hypothesis_check.verdict.


| Incorrect field | Actual | Gold |
| --- | --- | --- |
| hypothesis_check.verdict | supported | None |

[Console](../../runs/final_holdout_20261130/multi_agent/C25/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C25/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C25/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C25/events.json)

### C29: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 7/9.

Why did US revenue fall this week?

Parsed target: `{'metric': 'revenue', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: main_driver.dimension, main_driver.value.

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| main_driver.dimension | revenue_decomposition | category |
| main_driver.value | avg_unit_price | Outerwear & Coats |

[Console](../../runs/final_holdout_20261130/multi_agent/C29/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C29/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C29/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C29/events.json)

### C33: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 1/9.

Why are US orders taking longer to ship this week?

Parsed target: `{'metric': 'orders', 'country': 'United States', 'department': None}`. Gold scope: `{'country': 'United States'}`.

Gold mismatches: metric, anomaly_exists, baseline_8p_mean, comparison_period_value, current_period_value, root_cause_type, main_driver.dimension, main_driver.value.

- Verifier: Missing shipping-time data to test the proposed mechanism: get_shipping_times tool result is not present in the recorded results.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| metric | orders | avg_ship_days |
| anomaly_exists | False | True |
| baseline_8p_mean | 489.75 | 1.501836 |
| comparison_period_value | 496 | 1.501418 |
| current_period_value | 488 | 1.7583 |
| root_cause_type | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | None | distribution_center |
| main_driver.value | None | Chicago IL |

[Console](../../runs/final_holdout_20261130/multi_agent/C33/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C33/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C33/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C33/events.json)

### C35: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: None/9.

Why did China's average delivery time increase this week?

Parsed target: `{'metric': 'avg_delivery_days', 'country': 'China', 'department': None}`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- Verifier: Missing tool to validate delivery-time hypothesis: please run get_shipping_times to obtain shipping/delivery metrics and confirm if fulfillment delays align with the observed increase.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/multi_agent/C35/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C35/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C35/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C35/events.json)

### C39: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U+`; gold fields: 8/9.

Is the cancellation rate abnormal this week? If so, where is it coming from?

Parsed target: `{'metric': 'cancel_rate', 'country': None, 'department': None}`. Gold scope: `all`.

Gold mismatches: root_cause_type.

- The observed country's own cancellation-rate increase dominates its mix effect; use country_cancel_spike with the observed country.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | mix_shift | country_cancel_spike |

[Console](../../runs/final_holdout_20261130/multi_agent/C39/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C39/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C39/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C39/events.json)

### C49: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U-`; gold fields: 2/9.

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Parsed target: `{'metric': 'return_rate', 'country': 'Belgium', 'department': None}`. Gold scope: `all`.

Gold mismatches: anomaly_exists, baseline_8p_mean, comparison_period_value, current_period_value, root_cause_type, main_driver.dimension, main_driver.value.

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Country mix_shift contradicts the observed country rate/mix effects: own-rate changes exceed denominator-weight changes.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| anomaly_exists | True | False |
| baseline_8p_mean | 0.1014697626539732 | 0.082226 |
| comparison_period_value | 0.08571428571428572 | 0.078371 |
| current_period_value | 0.3333333333333333 | 0.084583 |
| root_cause_type | mix_shift | no_anomaly |
| main_driver.dimension | country | None |
| main_driver.value | Belgium | None |

[Console](../../runs/final_holdout_20261130/multi_agent/C49/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C49/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C49/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C49/events.json)

### C52: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U-`; gold fields: 7/9.

China's revenue dropped sharply versus last week. What went wrong?

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`. Gold scope: `{'country': 'China'}`.

Gold mismatches: root_cause_type, hypothesis_check.verdict.

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

| Incorrect field | Actual | Gold |
| --- | --- | --- |
| root_cause_type | no_anomaly | no_anomaly_calendar_effect |
| hypothesis_check.verdict | supported | None |

[Console](../../runs/final_holdout_20261130/multi_agent/C52/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C52/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C52/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C52/events.json)

### C55: unresolved validation/verifier checks

Status: `failed_checks`; detection: `U-`; gold fields: None/9.

Units sold in China fell versus last week. Is Chinese demand slumping?

Parsed target: `{'metric': 'units', 'country': 'China', 'department': None}`. Gold scope: `{'country': 'China'}`.

Gold mismatches: none recorded / unavailable.

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

| Incorrect field | Actual | Gold |
| --- | --- | --- |

[Console](../../runs/final_holdout_20261130/multi_agent/C55/console.log) · [Result](../../runs/final_holdout_20261130/multi_agent/C55/result.json) · [SQL evidence](../../runs/final_holdout_20261130/multi_agent/C55/queries.json) · [Events](../../runs/final_holdout_20261130/multi_agent/C55/events.json)
