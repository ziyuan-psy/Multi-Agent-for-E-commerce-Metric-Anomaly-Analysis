# Failure and partial-success analysis — content rubric

Correct fields receive credit even on failed runtime checks. Required-field errors, missing data, ignored extra information and delivery problems are listed separately. Original classifications are preserved in [legacy analysis](../final_evaluation_legacy_end_to_end/failure_analysis.md).

## Main observations

- Both agent systems have identical saved-flag detection outcomes: TP=11, FP=1, FN=3, TN=2. This includes unpublished drafts, not just delivered answers.
- Two agents improve cause-type matching from 7/14 to 8/14 and explicit-hypothesis verdicts from 3/5 to 4/5 in this single run. Cause + driver remains 6/14 for both, and all-three-KPI correctness remains 9/17.
- The scope/metric problems remain: C03 misses the department-filtered return-rate current value; C05/C09 incorrectly narrow site-wide questions to a hypothesis country; C49 uses Belgium rather than site-wide; C33 selects order counts rather than shipping time.
- Evidence/integration problems remain: C15/C19 need session evidence not available in their selected orders tool path; C22/C35/C55 lack accepted headline KPI values in the saved output. Raw categorical fields can still receive credit, but KPI values are never reconstructed by this analysis.
- C25 demonstrates the extra-information rule; C29 separates a correct price mechanism from missing category localization; C39 separates correct detection/numbers from a wrong cause type. See [case narratives](presentation_cases.md).
- Fixed SQL has no saved diagnostic object on 13/17 cases; absence is retained as missing, not silently discarded or marked normal.

## Fixed SQL

### C03

Why did the women's department return rate go up this week?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'department': 'Women'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | return_rate |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 0.096362 |
| comparison_period_value | False | None | 0.080704 |
| baseline_8p_mean | False | None | 0.083709 |
| root_cause_type | False | None | category_return_spike |
| main_driver.dimension | False | None | category |
| main_driver.value | False | None | Swim |

Independent consistency/delivery notes:

- ValueError: This minimal playbook supports department scope for revenue only.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C03/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C03/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C03/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C03/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C03/report_check.json)

### C05

Returns went up this week. Is Brazil behind the higher return rate?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/9. Original strict full success: False.

Parsed target: `None`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | return_rate |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 0.091605 |
| comparison_period_value | False | None | 0.078371 |
| baseline_8p_mean | False | None | 0.082226 |
| root_cause_type | False | None | category_return_spike |
| main_driver.dimension | False | None | category |
| main_driver.value | False | None | Outerwear & Coats |
| hypothesis_check.verdict | False | None | rejected |

Independent consistency/delivery notes:

- ValueError: The public question does not identify a supported dictionary metric.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C05/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C05/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C05/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C05/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C05/report_check.json)

### C09

Total revenue grew strongly this week. Is China the reason?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/9. Original strict full success: False.

Parsed target: `None`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | revenue |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 202827.04 |
| comparison_period_value | False | None | 190945.27 |
| baseline_8p_mean | False | None | 184217.05 |
| root_cause_type | False | None | channel_traffic_spike |
| main_driver.dimension | False | None | traffic_source |
| main_driver.value | False | None | Display |
| hypothesis_check.verdict | False | None | rejected |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C09/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C09/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C09/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C09/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C09/report_check.json)

### C12

Brazil's revenue fell this week. Is it because conversion got worse?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/9. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | revenue |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 23488.39 |
| comparison_period_value | False | None | 27319.89 |
| baseline_8p_mean | False | None | 27004.90625 |
| root_cause_type | False | None | channel_traffic_drop |
| main_driver.dimension | False | None | traffic_source |
| main_driver.value | False | None | Facebook |
| hypothesis_check.verdict | False | None | rejected |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C12/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C12/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C12/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C12/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C12/report_check.json)

### C15

Why did the UK's order count fall this week?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'United Kingdom'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | orders |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 80 |
| comparison_period_value | False | None | 99 |
| baseline_8p_mean | False | None | 97.5 |
| root_cause_type | False | None | channel_traffic_drop |
| main_driver.dimension | False | None | traffic_source |
| main_driver.value | False | None | Search |

Independent consistency/delivery notes:

- ValueError: Anomalous order-count attribution is outside this minimal playbook.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C15/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C15/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C15/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C15/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C15/report_check.json)

### C19

Why did Brazil's order count fall this week?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | orders |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 282 |
| comparison_period_value | False | None | 322 |
| baseline_8p_mean | False | None | 317.75 |
| root_cause_type | False | None | funnel_conversion_drop |
| main_driver.dimension | False | None | browser |
| main_driver.value | False | None | Safari |

Independent consistency/delivery notes:

- ValueError: Anomalous order-count attribution is outside this minimal playbook.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C19/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C19/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C19/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C19/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C19/report_check.json)

### C22

Why did the average order value in the US drop this week?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | aov |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 69.194693 |
| comparison_period_value | False | None | 85.071452 |
| baseline_8p_mean | False | None | 84.981518 |
| root_cause_type | False | None | aov_drop_basket_size |
| main_driver.dimension | False | None | revenue_decomposition |
| main_driver.value | False | None | units_per_order |

Independent consistency/delivery notes:

- ValueError: Fixed attribution is not implemented for metric 'aov'.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C22/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C22/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C22/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C22/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C22/report_check.json)

### C25

What explains the decline in Brazil's revenue this week?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | revenue |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 23154.01 |
| comparison_period_value | False | None | 27319.89 |
| baseline_8p_mean | False | None | 27004.90625 |
| root_cause_type | False | None | aov_drop_basket_size |
| main_driver.dimension | False | None | revenue_decomposition |
| main_driver.value | False | None | units_per_order |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C25/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C25/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C25/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C25/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C25/report_check.json)

### C29

Why did US revenue fall this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TP`. Applicable fields: 6/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| main_driver.dimension | True | revenue_decomposition | category |
| main_driver.value | True | avg_unit_price | Outerwear & Coats |

[result.json](../../runs/final_holdout_20261130/sql_playbook/C29/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C29/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C29/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C29/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C29/report_check.json)

### C33

Why are US orders taking longer to ship this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `FN`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | True | orders | avg_ship_days |
| anomaly_exists | True | False | True |
| current_period_value | True | 488 | 1.7583 |
| comparison_period_value | True | 496 | 1.501418 |
| baseline_8p_mean | True | 489.75 | 1.501836 |
| root_cause_type | True | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | True | None | distribution_center |
| main_driver.value | True | None | Chicago IL |

[result.json](../../runs/final_holdout_20261130/sql_playbook/C33/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C33/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C33/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C33/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C33/report_check.json)

### C35

Why did China's average delivery time increase this week?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | avg_delivery_days |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 4.396092 |
| comparison_period_value | False | None | 3.999612 |
| baseline_8p_mean | False | None | 4.001218 |
| root_cause_type | False | None | fulfillment_delay_dc |
| main_driver.dimension | False | None | distribution_center |
| main_driver.value | False | None | Mobile AL |

Independent consistency/delivery notes:

- ValueError: Fixed attribution is not implemented for metric 'avg_delivery_days'.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C35/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C35/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C35/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C35/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C35/report_check.json)

### C39

Is the cancellation rate abnormal this week? If so, where is it coming from?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U+`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | cancel_rate |
| anomaly_exists | False | None | True |
| current_period_value | False | None | 0.131922 |
| comparison_period_value | False | None | 0.119812 |
| baseline_8p_mean | False | None | 0.119905 |
| root_cause_type | False | None | country_cancel_spike |
| main_driver.dimension | False | None | country |
| main_driver.value | False | None | Japan |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C39/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C39/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C39/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C39/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C39/report_check.json)

### C49

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U-`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | return_rate |
| anomaly_exists | False | None | False |
| current_period_value | False | None | 0.084583 |
| comparison_period_value | False | None | 0.078371 |
| baseline_8p_mean | False | None | 0.082226 |
| root_cause_type | False | None | no_anomaly |
| main_driver.dimension | False | None | None |
| main_driver.value | False | None | None |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C49/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C49/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C49/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C49/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C49/report_check.json)

### C52

China's revenue dropped sharply versus last week. What went wrong?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U-`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | revenue |
| anomaly_exists | False | None | False |
| current_period_value | False | None | 61756.54 |
| comparison_period_value | False | None | 67689.89 |
| baseline_8p_mean | False | None | 62682.32125 |
| root_cause_type | False | None | no_anomaly_calendar_effect |
| main_driver.dimension | False | None | None |
| main_driver.value | False | None | None |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C52/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C52/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C52/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C52/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C52/report_check.json)

### C55

Units sold in China fell versus last week. Is Chinese demand slumping?

Saved-object source: `none`. Runtime: `stopped`. Content detection: `U-`. Applicable fields: 0/9. Original strict full success: False.

Parsed target: `None`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | False | None | units |
| anomaly_exists | False | None | False |
| current_period_value | False | None | 1045 |
| comparison_period_value | False | None | 1158 |
| baseline_8p_mean | False | None | 1071.5 |
| root_cause_type | False | None | no_anomaly_calendar_effect |
| main_driver.dimension | False | None | None |
| main_driver.value | False | None | None |
| hypothesis_check.verdict | False | None | rejected |

Independent consistency/delivery notes:

- ValueError: The fixed hypothesis rules do not cover the explicit user concern.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/sql_playbook/C55/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C55/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C55/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C55/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C55/report_check.json)

## Single agent

### C03

Why did the women's department return rate go up this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TP`. Applicable fields: 7/8. Original strict full success: False.

Parsed target: `{'metric': 'return_rate', 'country': None, 'department': 'Women'}`; gold scope: `{'department': 'Women'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | True | 0.08873284391956592 | 0.096362 |

[result.json](../../runs/final_holdout_20261130/single_agent/C03/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C03/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C03/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C03/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C03/report_check.json)

### C05

Returns went up this week. Is Brazil behind the higher return rate?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `FN`. Applicable fields: 4/9. Original strict full success: False.

Parsed target: `{'metric': 'return_rate', 'country': 'Brasil', 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| anomaly_exists | True | False | True |
| current_period_value | True | 0.08207343412526998 | 0.091605 |
| root_cause_type | True | no_anomaly | category_return_spike |
| main_driver.dimension | True | None | category |
| main_driver.value | True | None | Outerwear & Coats |

[result.json](../../runs/final_holdout_20261130/single_agent/C05/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C05/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C05/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C05/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C05/report_check.json)

### C09

Total revenue grew strongly this week. Is China the reason?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TP`. Applicable fields: 6/9. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | True | 67862.05999999997 | 202827.04 |
| comparison_period_value | True | 67689.88999999996 | 190945.27 |
| baseline_8p_mean | True | 62682.32125000001 | 184217.05 |

[result.json](../../runs/final_holdout_20261130/single_agent/C09/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C09/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C09/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C09/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C09/report_check.json)

### C12

Brazil's revenue fell this week. Is it because conversion got worse?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 8/9. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'Brasil', 'department': None}`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| hypothesis_check.verdict | True | supported | rejected |

Independent consistency/delivery notes:

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

[result.json](../../runs/final_holdout_20261130/single_agent/C12/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C12/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C12/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C12/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C12/report_check.json)

### C15

Why did the UK's order count fall this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 6/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'United Kingdom', 'department': None}`; gold scope: `{'country': 'United Kingdom'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| main_driver.dimension | True | session_source | traffic_source |
| main_driver.value | True | unknown | Search |

Independent consistency/delivery notes:

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='unknown', with week_start; country totals are insufficient.

[result.json](../../runs/final_holdout_20261130/single_agent/C15/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C15/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C15/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C15/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C15/report_check.json)

### C19

Why did Brazil's order count fall this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 5/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'Brasil', 'department': None}`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | channel_traffic_drop | funnel_conversion_drop |
| main_driver.dimension | True | None | browser |
| main_driver.value | True | None | Safari |

Independent consistency/delivery notes:

- An anomaly report needs a main driver supported by a dimension breakdown; continue investigating.
- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source=None, with week_start; country totals are insufficient.

[result.json](../../runs/final_holdout_20261130/single_agent/C19/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C19/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C19/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C19/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C19/report_check.json)

### C22

Why did the average order value in the US drop this week?

Saved-object source: `model_prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 2/8. Original strict full success: False.

Parsed target: `{'metric': 'aov', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | False | None | 69.194693 |
| comparison_period_value | False | None | 85.071452 |
| baseline_8p_mean | False | None | 84.981518 |
| root_cause_type | True | mix_shift | aov_drop_basket_size |
| main_driver.dimension | True | traffic_source | revenue_decomposition |
| main_driver.value | True | Search | units_per_order |

Independent consistency/delivery notes:

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/single_agent/C22/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C22/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C22/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C22/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C22/report_check.json)

### C25

What explains the decline in Brazil's revenue this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 5/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'Brasil', 'department': None}`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | funnel_conversion_drop | aov_drop_basket_size |
| main_driver.dimension | True | browser | revenue_decomposition |
| main_driver.value | True | unknown | units_per_order |

Extra hypothesis content is recorded but excluded because this case has no gold user hypothesis.

Independent consistency/delivery notes:

- A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), inspect current/comparison plus eight baseline weeks, and identify the affected browser.

[result.json](../../runs/final_holdout_20261130/single_agent/C25/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C25/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C25/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C25/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C25/report_check.json)

### C29

Why did US revenue fall this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TP`. Applicable fields: 5/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | funnel_conversion_drop | price_drop |
| main_driver.dimension | True | browser | category |
| main_driver.value | True | IE | Outerwear & Coats |

[result.json](../../runs/final_holdout_20261130/single_agent/C29/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C29/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C29/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C29/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C29/report_check.json)

### C33

Why are US orders taking longer to ship this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `FN`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | True | orders | avg_ship_days |
| anomaly_exists | True | False | True |
| current_period_value | True | 488 | 1.7583 |
| comparison_period_value | True | 496 | 1.501418 |
| baseline_8p_mean | True | 489.75 | 1.501836 |
| root_cause_type | True | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | True | None | distribution_center |
| main_driver.value | True | None | Chicago IL |

[result.json](../../runs/final_holdout_20261130/single_agent/C33/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C33/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C33/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C33/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C33/report_check.json)

### C35

Why did China's average delivery time increase this week?

Saved-object source: `model_prediction`. Runtime: `failed_checks`. Content detection: `FN`. Applicable fields: 1/8. Original strict full success: False.

Parsed target: `{'metric': 'avg_delivery_days', 'country': 'China', 'department': None}`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| anomaly_exists | True | False | True |
| current_period_value | False | None | 4.396092 |
| comparison_period_value | False | None | 3.999612 |
| baseline_8p_mean | False | None | 4.001218 |
| root_cause_type | True | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | True | None | distribution_center |
| main_driver.value | True | None | Mobile AL |

Independent consistency/delivery notes:

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/single_agent/C35/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C35/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C35/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C35/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C35/report_check.json)

### C49

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `FP`. Applicable fields: 1/8. Original strict full success: False.

Parsed target: `{'metric': 'return_rate', 'country': 'Belgium', 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| anomaly_exists | True | True | False |
| current_period_value | True | 0.3333333333333333 | 0.084583 |
| comparison_period_value | True | 0.08571428571428572 | 0.078371 |
| baseline_8p_mean | True | 0.1014697626539732 | 0.082226 |
| root_cause_type | True | category_return_spike | no_anomaly |
| main_driver.dimension | True | category | None |
| main_driver.value | True | Shorts | None |

Extra hypothesis content is recorded but excluded because this case has no gold user hypothesis.

[result.json](../../runs/final_holdout_20261130/single_agent/C49/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C49/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C49/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C49/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C49/report_check.json)

### C52

China's revenue dropped sharply versus last week. What went wrong?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TN`. Applicable fields: 7/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | no_anomaly | no_anomaly_calendar_effect |

Extra hypothesis content is recorded but excluded because this case has no gold user hypothesis.

[result.json](../../runs/final_holdout_20261130/single_agent/C52/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C52/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C52/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C52/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C52/report_check.json)

### C55

Units sold in China fell versus last week. Is Chinese demand slumping?

Saved-object source: `model_prediction`. Runtime: `failed_checks`. Content detection: `TN`. Applicable fields: 4/9. Original strict full success: False.

Parsed target: `{'metric': 'units', 'country': 'China', 'department': None}`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | False | None | 1045 |
| comparison_period_value | False | None | 1158 |
| baseline_8p_mean | False | None | 1071.5 |
| root_cause_type | True | no_anomaly | no_anomaly_calendar_effect |
| hypothesis_check.verdict | True | not_applicable | rejected |

Independent consistency/delivery notes:

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/single_agent/C55/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C55/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C55/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C55/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C55/report_check.json)

## Two agents

### C03

Why did the women's department return rate go up this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TP`. Applicable fields: 7/8. Original strict full success: False.

Parsed target: `{'metric': 'return_rate', 'country': None, 'department': 'Women'}`; gold scope: `{'department': 'Women'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | True | 0.08873284391956592 | 0.096362 |

[result.json](../../runs/final_holdout_20261130/multi_agent/C03/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C03/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C03/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C03/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C03/report_check.json)

### C05

Returns went up this week. Is Brazil behind the higher return rate?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `FN`. Applicable fields: 4/9. Original strict full success: False.

Parsed target: `{'metric': 'return_rate', 'country': 'Brasil', 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| anomaly_exists | True | False | True |
| current_period_value | True | 0.08207343412526998 | 0.091605 |
| root_cause_type | True | no_anomaly | category_return_spike |
| main_driver.dimension | True | None | category |
| main_driver.value | True | None | Outerwear & Coats |

[result.json](../../runs/final_holdout_20261130/multi_agent/C05/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C05/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C05/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C05/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C05/report_check.json)

### C09

Total revenue grew strongly this week. Is China the reason?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 2/9. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | True | 67862.05999999997 | 202827.04 |
| comparison_period_value | True | 67689.88999999996 | 190945.27 |
| baseline_8p_mean | True | 62682.32125000001 | 184217.05 |
| root_cause_type | True | no_anomaly | channel_traffic_spike |
| main_driver.dimension | True | country | traffic_source |
| main_driver.value | True | China | Display |
| hypothesis_check.verdict | True | supported | rejected |

Independent consistency/delivery notes:

- Anomaly flag is true but cause is a no-anomaly label.
- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion, hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- An anomalous metric cannot use a no_anomaly label. Select a mechanism supported by the observed session/conversion changes.

[result.json](../../runs/final_holdout_20261130/multi_agent/C09/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C09/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C09/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C09/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C09/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C09/handoff.md)

### C15

Why did the UK's order count fall this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 6/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'United Kingdom', 'department': None}`; gold scope: `{'country': 'United Kingdom'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| main_driver.dimension | True | session_source | traffic_source |
| main_driver.value | True | None | Search |

Independent consistency/delivery notes:

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level evidence to distinguish traffic vs. conversion. The recorded results do not include get_sessions(country) for United Kingdom; you need session-level data (sessions, purchase_sessions, conversion_rate) by week to support the proposed mechanism.

[result.json](../../runs/final_holdout_20261130/multi_agent/C15/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C15/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C15/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C15/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C15/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C15/handoff.md)

### C19

Why did Brazil's order count fall this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 5/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'Brasil', 'department': None}`; gold scope: `{'country': 'Brasil'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | channel_traffic_drop | funnel_conversion_drop |
| main_driver.dimension | True | session_source | browser |
| main_driver.value | True | None | Safari |

Independent consistency/delivery notes:

- A channel traffic cause needs current/comparison session and conversion evidence from events for session_source='None', with week_start; country totals are insufficient.
- Verifier: Missing session-level traffic evidence to confirm channel-traffic drop (requires get_sessions for Brasil). The recorded results include get_orders but the corresponding get_sessions data is not available due to the failure/absence of a successful get_sessions query.

[result.json](../../runs/final_holdout_20261130/multi_agent/C19/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C19/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C19/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C19/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C19/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C19/handoff.md)

### C22

Why did the average order value in the US drop this week?

Saved-object source: `model_prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 5/8. Original strict full success: False.

Parsed target: `{'metric': 'aov', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | False | None | 69.194693 |
| comparison_period_value | False | None | 85.071452 |
| baseline_8p_mean | False | None | 84.981518 |

Independent consistency/delivery notes:

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/multi_agent/C22/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C22/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C22/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C22/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C22/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C22/handoff.md)

### C25

What explains the decline in Brazil's revenue this week?

Saved-object source: `prediction`. Runtime: `completed`. Content detection: `TP`. Applicable fields: 8/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'Brasil', 'department': None}`; gold scope: `{'country': 'Brasil'}`.

All applicable requested fields match.

Extra hypothesis content is recorded but excluded because this case has no gold user hypothesis.

[result.json](../../runs/final_holdout_20261130/multi_agent/C25/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C25/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C25/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C25/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C25/report_check.json)

### C29

Why did US revenue fall this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 6/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| main_driver.dimension | True | revenue_decomposition | category |
| main_driver.value | True | avg_unit_price | Outerwear & Coats |

Independent consistency/delivery notes:

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

[result.json](../../runs/final_holdout_20261130/multi_agent/C29/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C29/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C29/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C29/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C29/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C29/handoff.md)

### C33

Why are US orders taking longer to ship this week?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `FN`. Applicable fields: 0/8. Original strict full success: False.

Parsed target: `{'metric': 'orders', 'country': 'United States', 'department': None}`; gold scope: `{'country': 'United States'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| metric | True | orders | avg_ship_days |
| anomaly_exists | True | False | True |
| current_period_value | True | 488 | 1.7583 |
| comparison_period_value | True | 496 | 1.501418 |
| baseline_8p_mean | True | 489.75 | 1.501836 |
| root_cause_type | True | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | True | None | distribution_center |
| main_driver.value | True | None | Chicago IL |

Independent consistency/delivery notes:

- Verifier: Missing shipping-time data to test the proposed mechanism: get_shipping_times tool result is not present in the recorded results.

[result.json](../../runs/final_holdout_20261130/multi_agent/C33/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C33/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C33/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C33/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C33/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C33/handoff.md)

### C35

Why did China's average delivery time increase this week?

Saved-object source: `model_prediction`. Runtime: `failed_checks`. Content detection: `FN`. Applicable fields: 1/8. Original strict full success: False.

Parsed target: `{'metric': 'avg_delivery_days', 'country': 'China', 'department': None}`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| anomaly_exists | True | False | True |
| current_period_value | False | None | 4.396092 |
| comparison_period_value | False | None | 3.999612 |
| baseline_8p_mean | False | None | 4.001218 |
| root_cause_type | True | no_anomaly | fulfillment_delay_dc |
| main_driver.dimension | True | None | distribution_center |
| main_driver.value | True | None | Mobile AL |

Independent consistency/delivery notes:

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- Verifier: Missing tool to validate delivery-time hypothesis: please run get_shipping_times to obtain shipping/delivery metrics and confirm if fulfillment delays align with the observed increase.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/multi_agent/C35/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C35/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C35/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C35/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C35/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C35/handoff.md)

### C39

Is the cancellation rate abnormal this week? If so, where is it coming from?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TP`. Applicable fields: 7/8. Original strict full success: False.

Parsed target: `{'metric': 'cancel_rate', 'country': None, 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | mix_shift | country_cancel_spike |

Independent consistency/delivery notes:

- The observed country's own cancellation-rate increase dominates its mix effect; use country_cancel_spike with the observed country.

[result.json](../../runs/final_holdout_20261130/multi_agent/C39/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C39/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C39/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C39/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C39/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C39/handoff.md)

### C49

Belgium's return rate jumped this week. Is the site-wide return rate abnormal?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `FP`. Applicable fields: 1/8. Original strict full success: False.

Parsed target: `{'metric': 'return_rate', 'country': 'Belgium', 'department': None}`; gold scope: `all`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| anomaly_exists | True | True | False |
| current_period_value | True | 0.3333333333333333 | 0.084583 |
| comparison_period_value | True | 0.08571428571428572 | 0.078371 |
| baseline_8p_mean | True | 0.1014697626539732 | 0.082226 |
| root_cause_type | True | mix_shift | no_anomaly |
| main_driver.dimension | True | country | None |
| main_driver.value | True | Belgium | None |

Independent consistency/delivery notes:

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: hypothesis explanation. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.
- Country mix_shift contradicts the observed country rate/mix effects: own-rate changes exceed denominator-weight changes.

[result.json](../../runs/final_holdout_20261130/multi_agent/C49/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C49/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C49/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C49/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C49/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C49/handoff.md)

### C52

China's revenue dropped sharply versus last week. What went wrong?

Saved-object source: `prediction`. Runtime: `failed_checks`. Content detection: `TN`. Applicable fields: 7/8. Original strict full success: False.

Parsed target: `{'metric': 'revenue', 'country': 'China', 'department': None}`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| root_cause_type | True | no_anomaly | no_anomaly_calendar_effect |

Extra hypothesis content is recorded but excluded because this case has no gold user hypothesis.

Independent consistency/delivery notes:

- Leave channel contribution and ranking statements to code; remove them from model prose. Rewrite these fields: conclusion. Delete all cross-channel comparisons, including negations such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY against its OWN baseline; do not compare its size or role with other channels.

[result.json](../../runs/final_holdout_20261130/multi_agent/C52/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C52/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C52/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C52/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C52/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C52/handoff.md)

### C55

Units sold in China fell versus last week. Is Chinese demand slumping?

Saved-object source: `model_prediction`. Runtime: `failed_checks`. Content detection: `TN`. Applicable fields: 5/9. Original strict full success: False.

Parsed target: `{'metric': 'units', 'country': 'China', 'department': None}`; gold scope: `{'country': 'China'}`.

| Requested field | Present | Saved value | Gold |
| --- | --- | --- | --- |
| current_period_value | False | None | 1045 |
| comparison_period_value | False | None | 1158 |
| baseline_8p_mean | False | None | 1071.5 |
| root_cause_type | True | no_anomaly | no_anomaly_calendar_effect |

Independent consistency/delivery notes:

- Invalid final JSON: Missing overall headline evidence: query current_value/current_revenue, comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.
- No valid prediction for report acceptance.

[result.json](../../runs/final_holdout_20261130/multi_agent/C55/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C55/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C55/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C55/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C55/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C55/handoff.md)
