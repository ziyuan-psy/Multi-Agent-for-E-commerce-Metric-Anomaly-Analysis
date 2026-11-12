# Validation report (test)

## C03

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+15.1% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=10.12pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-2.4% |
| expected driver is the top contributor | ✅ | top=Swim |
| driver explains >= 50% of the change | ✅ | share=134.6% |

## C05

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+11.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=6.41pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.0% |
| expected driver is the top contributor | ✅ | top=Outerwear & Coats |
| driver explains >= 50% of the change | ✅ | share=101.5% |
| not concentrated in one country | ✅ | top=China share=47.3% |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C09

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+10.1% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=5.10pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.4% |
| expected driver is the top contributor | ✅ | top=Display |
| driver explains >= 50% of the change | ✅ | share=103.5% |
| claim: cvr_by_source[YouTube].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0005 |
| not concentrated in one country | ✅ | top=China share=27.8% |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C12

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-13.0% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=8.02pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.5% |
| expected driver is the top contributor | ✅ | top=Facebook |
| driver explains >= 50% of the change | ✅ | share=100.4% |
| claim: cvr_by_source[Facebook].change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0168 |
| claim: sessions_by_source[Facebook].change_vs_baseline lt -0.3 | ✅ | value=-0.5000 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C15

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-17.9% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=12.95pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.5% |
| expected driver is the top contributor | ✅ | top=Search |
| driver explains >= 50% of the change | ✅ | share=97.1% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.05 | ✅ | value=-0.0179 |

## C19

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-11.3% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=6.25pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.4% |
| expected driver is the top contributor | ✅ | top=Safari |
| driver explains >= 50% of the change | ✅ | share=101.3% |
| claim: sessions_br.change_vs_baseline abs_lt 0.03 | ✅ | value=0.0027 |

## C22

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-18.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=13.58pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.2% |
| expected driver is the top contributor | ✅ | top=units_per_order |
| claim: aup_series.change_vs_baseline abs_lt 0.03 | ✅ | value=0.0023 |
| claim: orders_series.change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0036 |

## C25

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-14.3% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=9.26pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.5% |
| expected driver is the top contributor | ✅ | top=units_per_order |
| claim: orders_series.change_vs_baseline abs_lt 0.03 | ✅ | value=0.0039 |
| claim: aup_series.change_vs_baseline abs_lt 0.03 | ✅ | value=0.0001 |

## C29

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-8.7% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.68pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.2% |
| expected driver is the top contributor | ✅ | top=Outerwear & Coats |
| driver explains >= 50% of the change | ✅ | share=99.7% |
| claim: units_by_category[Outerwear & Coats].change_vs_baseline abs_lt 0.1 | ✅ | value=-0.0278 |

## C33

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+17.1% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=12.08pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.1% |
| expected driver is the top contributor | ✅ | top=Chicago IL |
| driver explains >= 50% of the change | ✅ | share=98.3% |
| claim: by_dc[Memphis TN].change_vs_baseline abs_lt 0.05 | ✅ | value=-0.0046 |

## C35

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+9.9% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.87pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Mobile AL |
| driver explains >= 50% of the change | ✅ | share=100.6% |

## C39

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+10.0% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=5.02pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.2% |
| expected driver is the top contributor | ✅ | top=Japan |
| driver explains >= 50% of the change | ✅ | share=96.8% |
| claim: by_country[Japan].current_weight lt 0.05 | ✅ | value=0.0244 |

## C42

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-15.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=10.40pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=YouTube |
| driver explains >= 50% of the change | ✅ | share=88.0% |
| change is mix-driven (mix_share >= 60%) | ✅ | mix_share=100.0% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0002 |
| claim: cvr_by_source[YouTube].change_vs_baseline abs_lt 0.05 | ✅ | value=0.0003 |

## C45

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-13.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=8.58pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=YouTube |
| driver explains >= 50% of the change | ✅ | share=88.0% |
| change is mix-driven (mix_share >= 60%) | ✅ | mix_share=100.7% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0002 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C49

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+2.9% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=2.13pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.0% |
| claim: by_country[Belgium].change_vs_baseline gt 0.5 | ✅ | value=2.2989 |
| claim: by_country[Belgium].current_weight lt 0.03 | ✅ | value=0.0124 |

## C52

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-1.5% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.52pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.5% |
| claim: headline.change_vs_comparison lt -0.05 | ✅ | value=-0.0877 |
| claim: prev_week_check.change_vs_baseline gt 0.05 | ✅ | value=0.0962 |

## C55

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-2.5% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=2.53pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-2.5% |
| claim: headline.change_vs_comparison lt -0.05 | ✅ | value=-0.0976 |
| claim: prev_week_check.change_vs_baseline gt 0.05 | ✅ | value=0.0967 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |
