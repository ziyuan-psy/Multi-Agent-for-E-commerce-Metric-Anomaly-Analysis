# Validation report (train)

## C01

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+32.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=27.37pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.0% |
| expected driver is the top contributor | ✅ | top=Jeans |
| driver explains >= 50% of the change | ✅ | share=101.5% |
| driver share >= 75% | ✅ | share=101.5% |
| claim: by_category.rest_share abs_lt 0.25 | ✅ | value=-0.0150 |
| not concentrated in one country | ✅ | top=China share=44.3% |

## C02

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+16.1% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=11.07pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.0% |
| expected driver is the top contributor | ✅ | top=Intimates |
| driver explains >= 50% of the change | ✅ | share=120.1% |
| not concentrated in one country | ✅ | top=China share=48.1% |

## C04

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+28.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=23.57pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-2.3% |
| expected driver is the top contributor | ✅ | top=Sweaters |
| driver explains >= 50% of the change | ✅ | share=95.4% |

## C06

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+18.8% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=13.75pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.5% |
| expected driver is the top contributor | ✅ | top=Facebook |
| driver explains >= 50% of the change | ✅ | share=99.7% |
| claim: by_channel[Search].change_vs_baseline abs_lt 0.05 | ✅ | value=0.0095 |
| claim: cvr_by_source[Facebook].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0000 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C07

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+10.7% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=5.70pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.2% |
| expected driver is the top contributor | ✅ | top=Email |
| driver explains >= 50% of the change | ✅ | share=103.8% |
| claim: cvr_by_source[Email].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0049 |
| claim: sessions_by_source[Email].change_vs_baseline gt 0.8 | ✅ | value=1.2036 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C08

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+8.3% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.35pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.4% |
| expected driver is the top contributor | ✅ | top=Organic |
| driver explains >= 50% of the change | ✅ | share=112.6% |
| claim: headline.change_vs_comparison abs_lt 0.05 | ✅ | value=0.0038 |
| claim: cvr_by_source[Organic].change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0041 |

## C10

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+13.8% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=8.78pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.7% |
| expected driver is the top contributor | ✅ | top=Search |
| driver explains >= 50% of the change | ✅ | share=97.8% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0023 |

## C11

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-25.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=20.45pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.2% |
| expected driver is the top contributor | ✅ | top=Search |
| driver explains >= 50% of the change | ✅ | share=100.4% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0042 |
| claim: sessions_by_source[Adwords].change_vs_baseline lt -0.3 | ✅ | value=-0.4037 |

## C13

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-9.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.40pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.4% |
| expected driver is the top contributor | ✅ | top=Search |
| driver explains >= 50% of the change | ✅ | share=97.9% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0001 |
| not concentrated in one country | ✅ | top=China share=39.9% |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C14

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-12.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=7.60pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.5% |
| expected driver is the top contributor | ✅ | top=Search |
| driver explains >= 50% of the change | ✅ | share=94.7% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0007 |

## C16

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-10.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=5.41pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.4% |
| expected driver is the top contributor | ✅ | top=Safari |
| driver explains >= 50% of the change | ✅ | share=98.7% |
| claim: sessions_total.change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0031 |
| claim: cvr_by_browser[Chrome].change_vs_baseline abs_lt 0.02 | ✅ | value=-0.0010 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C17

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-8.0% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.01pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Firefox |
| driver explains >= 50% of the change | ✅ | share=99.5% |
| claim: cvr_by_browser[Chrome].change_vs_baseline abs_lt 0.02 | ✅ | value=-0.0010 |
| claim: cvr_by_browser.rate_share gt 0.8 | ✅ | value=1.0000 |

## C18

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-10.0% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=5.00pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.2% |
| expected driver is the top contributor | ✅ | top=Chrome |
| driver explains >= 50% of the change | ✅ | share=99.2% |
| claim: sessions_us.change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0045 |
| claim: cvr_by_browser[Safari].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0026 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C20

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-10.2% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=5.24pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Safari |
| driver explains >= 50% of the change | ✅ | share=98.8% |
| claim: cvr_by_browser.rate_share gt 0.8 | ✅ | value=1.0000 |

## C21

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-19.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=14.61pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+1.5% |
| expected driver is the top contributor | ✅ | top=units_per_order |
| claim: orders_series.change_vs_baseline abs_lt 0.03 | ✅ | value=0.0097 |
| claim: aup_series.change_vs_baseline abs_lt 0.03 | ✅ | value=0.0114 |

## C23

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-13.3% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=8.26pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.4% |
| expected driver is the top contributor | ✅ | top=units_per_order |
| claim: orders_series.change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0041 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C24

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-17.0% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=12.01pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.5% |
| expected driver is the top contributor | ✅ | top=units_per_order |
| claim: aup_series.change_vs_baseline abs_lt 0.04 | ✅ | value=0.0116 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C26

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-8.7% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.70pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.0% |
| expected driver is the top contributor | ✅ | top=Outerwear & Coats |
| driver explains >= 50% of the change | ✅ | share=102.6% |
| claim: units_by_category[Outerwear & Coats].change_vs_comparison abs_lt 0.06 | ✅ | value=-0.0294 |

## C27

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-9.9% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.90pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.4% |
| expected driver is the top contributor | ✅ | top=Jeans |
| driver explains >= 50% of the change | ✅ | share=92.0% |
| claim: units_series.change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0041 |
| claim: units_by_category[Jeans].change_vs_baseline abs_lt 0.08 | ✅ | value=0.0234 |

## C28

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-9.7% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.66pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.0% |
| expected driver is the top contributor | ✅ | top=Jeans |
| driver explains >= 50% of the change | ✅ | share=96.4% |
| claim: units_by_category[Jeans].change_vs_baseline abs_lt 0.08 | ✅ | value=0.0150 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C30

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-9.5% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.45pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.8% |
| expected driver is the top contributor | ✅ | top=Jeans |
| driver explains >= 50% of the change | ✅ | share=86.4% |
| claim: units_by_category[Jeans].change_vs_baseline abs_lt 0.1 | ✅ | value=0.0364 |

## C31

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+21.3% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=16.28pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Houston TX |
| driver explains >= 50% of the change | ✅ | share=100.5% |
| claim: by_dc[Memphis TN].change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0004 |
| claim: by_dc[Chicago IL].change_vs_baseline abs_lt 0.03 | ✅ | value=-0.0000 |
| not concentrated in one country | ✅ | top=China share=32.7% |

## C32

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+11.1% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=6.12pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Memphis TN |
| driver explains >= 50% of the change | ✅ | share=100.6% |
| claim: by_dc[Chicago IL].change_vs_baseline abs_lt 0.03 | ✅ | value=0.0016 |
| not concentrated in one country | ✅ | top=China share=33.3% |

## C34

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+11.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=6.36pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Los Angeles CA |
| driver explains >= 50% of the change | ✅ | share=100.4% |
| not concentrated in one country | ✅ | top=China share=30.1% |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C36

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+17.2% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=12.15pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.2% |
| expected driver is the top contributor | ✅ | top=South Korea |
| driver explains >= 50% of the change | ✅ | share=99.5% |
| claim: by_country[China].change_vs_baseline abs_lt 0.05 | ✅ | value=0.0037 |
| claim: by_country[United States].change_vs_baseline abs_lt 0.05 | ✅ | value=-0.0168 |
| claim: by_country[South Korea].current_weight lt 0.1 | ✅ | value=0.0533 |

## C37

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+22.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=17.59pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.2% |
| expected driver is the top contributor | ✅ | top=Brasil |
| driver explains >= 50% of the change | ✅ | share=98.8% |
| claim: by_country[China].change_vs_baseline abs_lt 0.05 | ✅ | value=0.0037 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C38

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+13.1% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=8.08pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.2% |
| expected driver is the top contributor | ✅ | top=France |
| driver explains >= 50% of the change | ✅ | share=100.5% |
| claim: by_country[China].change_vs_baseline abs_lt 0.05 | ✅ | value=0.0037 |
| claim: by_country[France].current_weight lt 0.1 | ✅ | value=0.0480 |

## C40

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+13.8% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=8.82pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.7% |
| expected driver is the top contributor | ✅ | top=United Kingdom |
| driver explains >= 50% of the change | ✅ | share=105.8% |

## C41

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-15.8% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=10.85pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=YouTube |
| driver explains >= 50% of the change | ✅ | share=87.5% |
| change is mix-driven (mix_share >= 60%) | ✅ | mix_share=100.1% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.02 | ✅ | value=0.0002 |
| claim: cvr_by_source[YouTube].change_vs_baseline abs_lt 0.02 | ✅ | value=0.0005 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C43

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+7.4% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=2.44pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |
| expected driver is the top contributor | ✅ | top=Email |
| driver explains >= 50% of the change | ✅ | share=94.9% |
| change is mix-driven (mix_share >= 60%) | ✅ | mix_share=99.8% |
| claim: cvr_by_source[Email].change_vs_baseline abs_lt 0.02 | ✅ | value=-0.0000 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C44

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-17.6% expected_anomaly=True |
| distance from 5% threshold >= 1.5pp | ✅ | margin=12.58pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.0% |
| expected driver is the top contributor | ✅ | top=YouTube |
| driver explains >= 50% of the change | ✅ | share=84.2% |
| change is mix-driven (mix_share >= 60%) | ✅ | mix_share=100.0% |
| claim: cvr_by_source[Adwords].change_vs_baseline abs_lt 0.04 | ✅ | value=-0.0005 |
| claim: cvr_by_source[Facebook].change_vs_baseline abs_lt 0.04 | ✅ | value=0.0000 |

## C46

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-1.0% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.01pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.2% |
| claim: headline.change_vs_comparison lt 0.0 | ✅ | value=-0.0234 |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C47

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-3.2% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=1.78pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.1% |

## C48

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+2.7% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=2.27pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.5% |
| hypothesis verdict matches expectation | ✅ | verdict=rejected |

## C50

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=+2.2% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=2.79pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=+0.2% |
| claim: by_country[Australia].change_vs_baseline gt 0.5 | ✅ | value=1.0898 |
| claim: by_country[Australia].current_weight lt 0.05 | ✅ | value=0.0216 |

## C51

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-1.4% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.59pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.4% |
| claim: headline.change_vs_comparison lt -0.05 | ✅ | value=-0.0866 |
| claim: prev_week_check.change_vs_baseline gt 0.05 | ✅ | value=0.0957 |

## C53

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-1.3% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=3.75pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-1.3% |
| claim: headline.change_vs_comparison lt -0.05 | ✅ | value=-0.0845 |
| claim: prev_week_check.change_vs_baseline gt 0.05 | ✅ | value=0.0948 |

## C54

| check | passed | detail |
|---|:---:|---|
| anomaly flag matches expectation | ✅ | change_vs_baseline=-0.4% expected_anomaly=False |
| distance from 5% threshold >= 1.5pp | ✅ | margin=4.59pp |
| clean base is NOT anomalous for this headline | ✅ | base change_vs_baseline=-0.4% |
| claim: headline.change_vs_comparison lt 0.0 | ✅ | value=-0.0387 |
| claim: by_country[China].contribution_share_wow gt 0.5 | ✅ | value=0.7931 |
