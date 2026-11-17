# C41 单次完整覆盖运行验收

运行目录：`runs/C41/coverage_f091fed6`。代码版本：`43417f024ea6deedecd2808886e6ef9a4cba4445`。分支：`feature/single-agent-evaluation`。

原始状态 **failed_checks**，`prediction=null`，验收 **未通过**。正式评分器已正常完成，但没有可评分的完整 prediction，因此 gold 是 **N/A**，不是 0/9。独立报告一致性检查未通过（No valid prediction for report acceptance）。

| 项目 | 实际记录 |
| --- | ---: |
| 工具调用 | 4 / 15 |
| 模型请求 | 7 |
| 输入 token | 72,092 |
| 输出 token | 3,492 |
| 总 token | 75,584 |
| 分析耗时 | 151.03 秒 |
| SQL 执行错误 | 0 |
| 空查询结果 | 2 |
| HTTP 错误 / 超时 | 0 / 0 |

保留课程模型、low、600 秒总时限、单请求 120 秒、零自动重试、16,384 输出上限、15 工具/18 模型请求/120,000 观测 token 预算和错误日志。七个请求均完整返回、记录 request ID，逐次用量之和与 stats 一致。实际执行原有同 Agent 两次修订；最后的失败反馈也被保存，所以 code_feedback 为三条，不代表执行了第三次修订。耗时为原始 stats.seconds，不包括导入、数据恢复、离线评分及文档整理。

## 未通过的证据链

- 原问题目标保留为 `conversion_rate`、全站范围，没有像旧 C01 那样改写指标；但未取得带 current_value、comparison_value、baseline_8p_mean 的全站转化率总体查询结果。
- 实际工具顺序：get_schema → get_revenue("All") → get_sessions("United States") → get_revenue("All")。All 在收入工具里是普通国家过滤值，不代表全站；两次收入查询均成功执行但返回零行，不能作为总体转化率证据。
- session 工具只查了美国，返回 45 条渠道/周记录；不能代替全站 session、purchase_sessions、转化率和来源权重的比较，也没有形成全站 rate/mix 分解。
- 通用缺失 headline 反馈仍推荐收入工具，不适合这个全站转化率任务。最后一条检查以 Invalid final JSON 开头，实际是 headline 证据绑定失败，不是 JSON 语法错误。
- 原始 model_prediction 定性草稿仍保留在 result.json：它标了 no_anomaly、无主因，并拒绝单一渠道转化变差的假设。该草稿没有绑定后的数值证据，不能按完整九项评分，也不能把其局部判断等同于验收通过。

## 运行结束后读取的 Gold 对照

Gold 要求全站 conversion_rate、anomaly_exists=true，当前 **23.8490%**、对比 **28.3715%**、八周均值 **28.3402%**；root_cause_type 为 **mix_shift**，主因 **session_source=YouTube**，用户“某个渠道自身转化变差”的假设为 rejected。

Gold 描述的是低转化 YouTube 流量权重增加引起整体转化率下降，各渠道自身转化大致稳定。这些是运行后对照，不是本轮 Agent 已查证的全站结论；没有把 gold 数字填回预测，也没有改写原始状态。正式逐字段记录保留在 gold_check.json，所有 passed 均为 null，因为 prediction 不存在。

源代码哈希与运行前一致，密钥扫描通过。之前 56 项测试通过的代码与当前完全相同，因此没有重复运行测试。此次只新增 C41 数据文件（Git 忽略）、请求/查询/结果和验收说明，没有改 Agent、正式评分器或配置，没有额外完整重跑。未 commit 或 push。
