# C06：日期边界及 session CTE 修正后的验收

本次仅修正日期 / session SQL 提示和模板。保留 low、600 秒总时限、120 秒单次请求超时、16384 输出 token、零自动重试、15 次工具、18 次模型请求、120000 已观察 token 预算、错误日志及原有检查规则。源码校验见 provenance.json。

## 结果

本次运行状态 completed，现有程序检查通过。14 次模型请求全部正常返回，无 HTTP 500 或超时。但结构化 gold 只匹配 8/9：主因渠道被选成 Search，gold 为 Facebook，因此完整 C06 gold 验收未通过。

| 指标 | 本次 |
| --- | ---: |
| 耗时 | 97.23 秒 |
| 模型请求 | 14 |
| 工具调用 | 12/15 |
| SQL 成功 / 错误 | 11 / 0 |
| 输入 token | 109,843 |
| 输出 token | 9,578 |
| 总 token | 119,421 |
| Gold 结构化字段 | 8/9 |

所有请求均返回用量；没有自动或手动重启模型运行。

## 本次修正及其验证

1. get_schema 从公共 business_calendar 派生 start / end_exclusive，Agent 使用 >= start AND < end_exclusive。Q3 / Q10 的基线区间为 [2026-09-07, 2026-11-02)，包含 11 月 1 日。最终 baseline_8p_mean = 27004.90625，匹配 gold。

2. get_schema 提供完整的 session 查询模板，直接复用 metric_dictionary 的会话粒度子查询。查询先按 session_id 聚合，再计算 sessions、purchase_sessions 和 conversion_rate；引用未定义 CTE 时返回具体名称及同一次 SQL 内定义的说明。本次全部 SQL 执行成功，Q11 已成功取得会话和转化率结果，不再出现上次 current_calc / last_calc 未定义的问题。

3. 11 项离线检查全部通过。新增检查覆盖周日最后一秒、下一周零点排除、多事件去重后的 session 计数、转化率，以及未定义 CTE 修正后可执行的行为。

## Gold 字段

| 字段 | Agent | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | 是 |
| anomaly_exists | True | True | 是 |
| baseline_8p_mean | 27004.90625 | 27004.90625 | 是 |
| comparison_period_value | 27319.89 | 27319.89 | 是 |
| current_period_value | 32069.52 | 32069.52 | 是 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | 是 |
| main_driver.dimension | traffic_source | traffic_source | 是 |
| main_driver.value | Search | Facebook | 否 |
| hypothesis_check.verdict | rejected | rejected | 是 |

当前值、上周值、八周均值均正确，错误转移到了归因判断。使用数据集的 1% 数值容差，未放宽原有验收标准。

## 剩余归因问题

Agent 把本周收入最高的 Search 当成收入增长的主因。它自己的 Q7 已查询到：

| 渠道 | 上周收入 | 本周收入 | 环比增量 |
| --- | ---: | ---: | ---: |
| Facebook | 6875.81 | 11740.23 | +4864.42 |
| Search | 12428.52 | 12340.43 | -88.09 |

Facebook 才是最大增长贡献者；Search 本周收入略降。最终报告还混淆了 Search 的前后两周收入，存在未整理的句子。

Q11 只查询了 Brazil 总体 sessions（1354 → 1593）和转化率，未按主因渠道细分，因此不能单独证明 Search 或 Facebook 的流量机制。现有程序检查只确认有合法 session/conversion 查询及算术一致性，不会证明主因选择正确；completed 不等于通过 gold。

未将这一项新归因错误扩展成额外逻辑修改或额外模型运行。原始最终答案、查询和 token 记录保持不变。

## 与上一次 low 对照

| 指标 | 修正前 low | 本次 low |
| --- | ---: | ---: |
| 运行状态 | failed_checks | completed |
| Gold | 8/9，基线错误 | 8/9，主因渠道错误 |
| 耗时 | 67.81 秒 | 97.23 秒 |
| 工具调用 | 6 | 12 |
| 模型请求 | 9 | 14 |
| 已报告总 token | 79,732 | 119,421 |

这是两次单独运行，不能推断稳定性或一般错误率。本次未复现 HTTP 500。

## 运行文件

- result.json / queries.json / events.json / report.md：原始运行输出。
- requests.jsonl：逐请求耗时、request ID、finish_reason 和用量。
- gold_check.json：离线结构化 gold 核对。
- verification.json：目标修正、剩余错误和 API 结果。
- provenance.json：参数、源码哈希及修改范围。

Gold 仅在运行结束后由开发者离线读取，未传给 Agent。
