# Presentation cases — content and delivery kept separate

Purposeful examples illustrate the revised rubric and its limits; they do not replace the full 17-case table or establish a causal effect of the Verifier.

## C25: Extra hypothesis is ignored; core diagnosis receives credit

双 agent 诊断了正确的 basket-size decline、units_per_order 和三个 KPI。Gold 没有用户假设，因此多输出的 supported 不再扣核心诊断分；本案适用字段为 8/8。单 agent 的机制和 driver 仍不匹配。

| Method | Saved flag outcome | Cause correct | Driver correct | 3 KPIs correct | Applicable fields | Runtime | Original full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed SQL | U+ | False | False | False | 0/8 | stopped | False |
| Single agent | TP | False | False | True | 5/8 | failed_checks | False |
| Two agents | TP | True | True | True | 8/8 | completed | False |

- **Fixed SQL**: source=`none`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/sql_playbook/C25/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C25/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C25/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C25/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C25/report_check.json)
- **Single agent**: source=`prediction`; unpublished draft=True. [result.json](../../runs/final_holdout_20261130/single_agent/C25/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C25/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C25/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C25/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C25/report_check.json)
- **Two agents**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/multi_agent/C25/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C25/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C25/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C25/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C25/report_check.json)

Recorded verifier reviews (unchanged):

```json
[
  {
    "decision": "revise",
    "issues": [
      "Missing tool result to support a mix-shift cause: get_revenue_decomposition is not in the recorded successful tool results."
    ],
    "required_queries": [
      "get_revenue_decomposition"
    ]
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C39: Correct components receive credit despite failed delivery

双 agent 的异常标志、KPI 和 Japan driver 都正确，原因类型却误判为 mix_shift。新口径分别给正确字段分数，原因类型不得分；原始 failed_checks 和交付失败不变。Verifier 两次 pass 仍未识别机制错误。

| Method | Saved flag outcome | Cause correct | Driver correct | 3 KPIs correct | Applicable fields | Runtime | Original full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed SQL | U+ | False | False | False | 0/8 | stopped | False |
| Single agent | TP | True | True | True | 8/8 | completed | True |
| Two agents | TP | False | True | True | 7/8 | failed_checks | False |

- **Fixed SQL**: source=`none`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/sql_playbook/C39/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C39/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C39/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C39/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C39/report_check.json)
- **Single agent**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/single_agent/C39/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C39/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C39/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C39/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C39/report_check.json)
- **Two agents**: source=`prediction`; unpublished draft=True. [result.json](../../runs/final_holdout_20261130/multi_agent/C39/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C39/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C39/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C39/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C39/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C39/handoff.md)

Recorded verifier reviews (unchanged):

```json
[
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C29: Correct mechanism does not imply correct localization

双 agent 识别 price_drop，因此原因类型得分；但 driver 是 avg_unit_price，未定位 gold 的商品类别 Outerwear & Coats，因此定位不得分。报告约束失败单独保留。

| Method | Saved flag outcome | Cause correct | Driver correct | 3 KPIs correct | Applicable fields | Runtime | Original full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed SQL | TP | True | False | True | 6/8 | completed | False |
| Single agent | TP | False | False | True | 5/8 | completed | False |
| Two agents | TP | True | False | True | 6/8 | failed_checks | False |

- **Fixed SQL**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/sql_playbook/C29/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C29/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C29/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C29/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C29/report_check.json)
- **Single agent**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/single_agent/C29/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C29/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C29/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C29/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C29/report_check.json)
- **Two agents**: source=`prediction`; unpublished draft=True. [result.json](../../runs/final_holdout_20261130/multi_agent/C29/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C29/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C29/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C29/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C29/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C29/handoff.md)

Recorded verifier reviews (unchanged):

```json
[
  {
    "decision": "revise",
    "issues": [
      "Missing get_revenue_decomposition tool results needed to confirm the mechanism (orders, units_per_order, avg_unit_price) behind the revenue drop."
    ],
    "required_queries": [
      "get_revenue_decomposition"
    ]
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C49: Content false alarm is visible even when publication was blocked

两种 agent 的保存内容都将 Belgium 的局部退货率当作 site-wide 目标，并判断异常。新内容评分都记 FP；双 agent 原始交付口径仍为 U−，因为报告未交付。这两个口径不能混用。

| Method | Saved flag outcome | Cause correct | Driver correct | 3 KPIs correct | Applicable fields | Runtime | Original full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed SQL | U- | False | False | False | 0/8 | stopped | False |
| Single agent | FP | False | False | False | 1/8 | completed | False |
| Two agents | FP | False | False | False | 1/8 | failed_checks | False |

- **Fixed SQL**: source=`none`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/sql_playbook/C49/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C49/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C49/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C49/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C49/report_check.json)
- **Single agent**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/single_agent/C49/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C49/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C49/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C49/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C49/report_check.json)
- **Two agents**: source=`prediction`; unpublished draft=True. [result.json](../../runs/final_holdout_20261130/multi_agent/C49/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C49/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C49/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C49/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C49/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C49/handoff.md)

Recorded verifier reviews (unchanged):

```json
[
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```

## C33: Wrong target metric remains an error

问题问美国订单发货耗时，两个 agent 都选了订单数。发货耗时 gold 当前 1.7583 天、基线 1.501836 天；模型按订单数 488 与 489.75 判断正常。新口径仍记 FN，并记录指标及 KPI 错误。

| Method | Saved flag outcome | Cause correct | Driver correct | 3 KPIs correct | Applicable fields | Runtime | Original full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed SQL | FN | False | False | False | 0/8 | completed | False |
| Single agent | FN | False | False | False | 0/8 | completed | False |
| Two agents | FN | False | False | False | 0/8 | failed_checks | False |

- **Fixed SQL**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/sql_playbook/C33/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C33/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C33/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C33/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C33/report_check.json)
- **Single agent**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/single_agent/C33/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C33/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C33/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C33/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C33/report_check.json)
- **Two agents**: source=`prediction`; unpublished draft=True. [result.json](../../runs/final_holdout_20261130/multi_agent/C33/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C33/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C33/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C33/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C33/report_check.json) · [handoff.md](../../runs/final_holdout_20261130/multi_agent/C33/handoff.md)

Recorded verifier reviews (unchanged):

```json
[
  {
    "decision": "revise",
    "issues": [
      "Missing analysis of shipping times; need get_shipping_times tool results to confirm if delays correlate with order volumes or other factors."
    ],
    "required_queries": []
  },
  {
    "decision": "revise",
    "issues": [
      "Missing shipping-time data to test the proposed mechanism: get_shipping_times tool result is not present in the recorded results."
    ],
    "required_queries": []
  }
]
```

## C12: Evidence and explicit hypothesis are separate dimensions

保存的两个 agent 输出均正确识别 channel_traffic_drop 与 Facebook，KPI 也正确。单 agent 错判用户 conversion 假设；双 agent 在 Verifier 要求补 sessions 后，假设判断也正确。不能再说单 agent 在本案完全没有正确诊断。

| Method | Saved flag outcome | Cause correct | Driver correct | 3 KPIs correct | Applicable fields | Runtime | Original full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed SQL | U+ | False | False | False | 0/9 | stopped | False |
| Single agent | TP | True | True | True | 8/9 | failed_checks | False |
| Two agents | TP | True | True | True | 9/9 | completed | True |

- **Fixed SQL**: source=`none`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/sql_playbook/C12/result.json) · [gold_check.json](../../runs/final_holdout_20261130/sql_playbook/C12/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/sql_playbook/C12/queries.json) · [events.json](../../runs/final_holdout_20261130/sql_playbook/C12/events.json) · [report_check.json](../../runs/final_holdout_20261130/sql_playbook/C12/report_check.json)
- **Single agent**: source=`prediction`; unpublished draft=True. [result.json](../../runs/final_holdout_20261130/single_agent/C12/result.json) · [gold_check.json](../../runs/final_holdout_20261130/single_agent/C12/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/single_agent/C12/queries.json) · [events.json](../../runs/final_holdout_20261130/single_agent/C12/events.json) · [report_check.json](../../runs/final_holdout_20261130/single_agent/C12/report_check.json)
- **Two agents**: source=`prediction`; unpublished draft=False. [result.json](../../runs/final_holdout_20261130/multi_agent/C12/result.json) · [gold_check.json](../../runs/final_holdout_20261130/multi_agent/C12/gold_check.json) · [queries.json](../../runs/final_holdout_20261130/multi_agent/C12/queries.json) · [events.json](../../runs/final_holdout_20261130/multi_agent/C12/events.json) · [report_check.json](../../runs/final_holdout_20261130/multi_agent/C12/report_check.json)

Recorded verifier reviews (unchanged):

```json
[
  {
    "decision": "revise",
    "issues": [
      "Missing channel-level session data to confirm traffic drop (need get_sessions to pair revenue with sessions). The current results show per-channel revenue changes but do not prove a traffic/attribution drop without sessions data."
    ],
    "required_queries": [
      "get_sessions"
    ]
  },
  {
    "decision": "pass",
    "issues": [],
    "required_queries": []
  }
]
```
