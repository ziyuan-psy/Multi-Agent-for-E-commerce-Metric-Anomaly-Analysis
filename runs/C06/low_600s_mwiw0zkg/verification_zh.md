# C06 low：600 秒总时限下的复跑与 gold 验收

运行代码仅将 reasoning_effort 从 high 改为 low；600 秒总时限、120 秒单次超时、16384 输出 token 上限、零自动重试、15 次工具、18 次模型请求、120000 已观察 token 预算、错误日志、提示词及数据库工具均保持原样。已用源码哈希验证，见 provenance.json。

## 结果

本次只运行一次 C06。全部 9 次模型请求正常返回，没有 HTTP 500、其他 HTTP 错误或超时。总耗时 67.81 秒。该记录只能说明本次未复现 500，不能证明 low 不会报 500。

运行状态为 failed_checks：最终答案缺少有效的 session / 转化率证据。结构化 gold 核对为 8/9，未完整通过。

| 指标 | 本次结果 |
| --- | ---: |
| 模型请求 | 9 |
| 工具调用 | 6/15（1 次 schema + 5 次 SQL 尝试） |
| SQL 成功 / 拒绝 | 4 / 1 |
| 输入 token | 71,107 |
| 输出 token | 8,625 |
| 总 token | 79,732 |
| 其中 reasoning token | 5,376 |
| 耗时 | 67.81 秒 |

所有请求均返回 usage；上述为 API 报告的 token 用量，未推算价格。8 项既有离线测试通过。

## 结构化 gold 核对

| 字段 | Agent 最终答案 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | revenue | 是 |
| anomaly_exists | True | True | 是 |
| baseline_8p_mean | 26657.49 | 27004.90625 | 否 |
| comparison_period_value | 27319.89 | 27319.89 | 是 |
| current_period_value | 32069.52 | 32069.52 | 是 |
| root_cause_type | channel_traffic_spike | channel_traffic_spike | 是 |
| main_driver.dimension | traffic_source | traffic_source | 是 |
| main_driver.value | Facebook | Facebook | 是 |
| hypothesis_check.verdict | rejected | rejected | 是 |

数字使用数据集的 1% 相对容差。基线值相对偏差约 1.2865%，超出容差。

## 未通过的具体原因

1. **基线截止日期少了一天。** Q2 使用 created_at < 2026-11-01 00:00:00，排除了 11 月 1 日；完整 W37–W44 应使用 < 2026-11-02 00:00:00。运行结束后，开发者只替换这个边界，在只读数据库上执行同一条 SQL，基线恢复为 27004.90625，与 gold 一致。原始 Agent 输出保持不变，修正结果没有算作 Agent 通过。详见 developer_date_check.json。

2. **缺少有效的流量机制证据。** 唯一 events 查询 Q4 引用了未定义的 current_calc / last_calc，按现有规则被拒绝。最终没有成功的 sessions、purchase_sessions、conversion_rate 查询；两次修订机会已用完，检查因此未通过。

此外，早期 Q3 将单周收入与 8 周总和相减，产生了错误的 mix_shift 推断；后续改成周均，但时间边界问题仍在。最终文字还把相对基线的通道差额描述为周环比，不能只依据匹配的根因标签认定完整分析正确。以上为离线复核发现，未修改提示词、SQL 工具、校验规则或重跑模型。

## 逐请求耗时

| 请求 | 秒 | finish_reason | 输出 token | reasoning token |
| --- | ---: | --- | ---: | ---: |
| 1 | 15.688 | tool_calls | 1427 | 1408 |
| 2 | 6.643 | tool_calls | 1073 | 640 |
| 3 | 4.014 | tool_calls | 601 | 256 |
| 4 | 8.926 | tool_calls | 1120 | 832 |
| 5 | 8.313 | stop | 1289 | 960 |
| 6 | 8.056 | tool_calls | 1090 | 448 |
| 7 | 4.726 | stop | 566 | 192 |
| 8 | 5.600 | tool_calls | 921 | 384 |
| 9 | 4.655 | stop | 538 | 256 |

成功请求的 Portkey trace ID 和上游 request ID 保存在 requests.jsonl。本次没有 HTTP 错误，因此没有新的错误响应体。

## 文件

- result.json / queries.json / events.json：原始 Agent 结果和证据。
- requests.jsonl：未修改的逐请求诊断日志。
- gold_check.json：离线结构化字段与查询支持检查。
- developer_date_check.json：仅修正日期边界的开发者离线 SQL 验证，与 Agent 证据分开。
- verification.json：运行、HTTP 错误检查与 gold 核对摘要。
- provenance.json：源码哈希与单一配置变化证明。

Gold 仅在模型运行结束后由开发者离线读取，未传给 Agent。
