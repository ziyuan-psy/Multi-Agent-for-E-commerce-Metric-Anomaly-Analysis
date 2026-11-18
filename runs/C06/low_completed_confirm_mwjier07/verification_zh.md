# C06：修正后代码的完整实跑确认

## 结论

未能确认 completed + gold 9/9。原始运行状态为 failed_checks，最终答案 gold 为 6/9。此次没有修改代码、提示词、检查规则、模型参数、时限或预算；也没有把离线重验通过替代本次实跑状态。

仅完整实跑一次，原始结果全部保留。

| 指标 | 本次结果 |
| --- | ---: |
| 原始状态 | failed_checks |
| Gold 结构化字段 | 6/9 |
| 耗时 | 46.41 秒 |
| 模型请求 | 7 |
| 工具调用 | 4/15 |
| SQL 成功 / 错误 | 3 / 0 |
| 输入 token | 56,420 |
| 输出 token | 4,634 |
| 总 token | 61,054 |
| HTTP 500 / 超时 | 0 / 0 |

## Gold 核对

| 字段 | 原始最终答案 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | 是 |
| anomaly_exists | True | True | 是 |
| baseline_8p_mean | 6689.703749999993 | 27004.90625 | 否 |
| comparison_period_value | 6875.809999999992 | 27319.89 | 否 |
| current_period_value | 11740.22999999999 | 32069.52 | 否 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | 是 |
| main_driver.dimension | traffic_source | traffic_source | 是 |
| main_driver.value | Facebook | Facebook | 是 |
| hypothesis_check.verdict | rejected | rejected | 是 |

## 实跑失败原因

Q2 正确使用收入归因模板，已经返回巴西总收入 32069.52、上周 27319.89、八周均值 27004.90625，以及 Facebook 的最大增量贡献 99.72%。第一次草稿的结构化字段正确，但缺少 session 证据，现有检查要求补查。

Q3 成功取得 Facebook 的九周会话数据，包括本周 sessions=612、purchase_sessions=153、conversion=25%，上周为 364、91、25%。但随后模型把待回答指标改成 sessions，并把总体范围变成 Facebook 渠道。

在下一轮反馈中，模型又将指标改回 revenue，却继续使用 Facebook 的 11740.23 / 6875.81 / 6689.70375 作为三个总体数值。Q4 只是给渠道数值换了 headline 别名，最终答案仍是渠道收入。

因此这是实际的指标/范围漂移，当前贡献核对正确发现了“全部渠道收入之和不等于最终报告的巴西总收入”。失败不是 HTTP 500、SQL 执行错误、超时或预算耗尽。两次同 Agent 修订机会用完后，运行结束为 failed_checks。

本次不能仅凭 Facebook 主因选择正确、或前一个草稿曾匹配 gold，就把最终结果记为成功。

## 保留的设置

- reasoning_effort=low，课程 LiteLLM/Portkey 模型。
- 总时限 600 秒；单次请求 timeout=120。
- 每次 max_completion_tokens=16384，num_retries=0。
- 15 次工具、18 次模型请求、120000 已观察 token 预算。
- 原有错误日志继续记录请求耗时、request ID 和用量。
- 源码哈希与上次离线验收后的代码完全一致，运行前后校验通过。

## 文件

- result.json：原始状态、最终答案、实际用量。
- queries.json：3 条原始 SQL 及查询结果。
- events.json：原始草稿、两次反馈和最终答案。
- requests.jsonl：全部 7 次正常模型响应记录。
- gold_check.json：对本次最终答案的 6/9 核对。
- verification.json：实跑确认结论和原始文件哈希。
- provenance.json：运行代码及参数。

Gold 只在模型运行结束后由开发者离线读取。本次确认失败，原始结果未改写。
