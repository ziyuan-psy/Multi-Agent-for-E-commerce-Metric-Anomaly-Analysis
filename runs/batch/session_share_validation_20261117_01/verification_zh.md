# C41 查询一致的 session 占比措辞：单次完整运行

只完整执行一次 C41，没有自动重跑。原始状态为 **failed_checks**，结构化 **gold 9/9**，独立报告一致性 **failed**，完整验收 false，批次退出码 1。新增的 session 占比一致性检查已通过；未通过的是原有排名措辞规则。

## 最小修正范围

- 不再一概禁止 share/weight/proportion。允许明确写出 `share of sessions`、`share of session traffic`、`session traffic weight` 等 session 分母表述。
- 用已有 session_source 查询结果检查所述来源及占比变化方向。默认与八周基线比较，明确写出 previous/last week 等表述时使用上周权重。否定方向与“稳定”也进行定向检查。
- 继续拒绝用 `share of conversions`、purchase session 占比替代 session 流量权重，以及分母不明确的占比表述。两种数值仍由代码分开填充，模型仍不生成数字或排名贡献说明。
- 同步调整原 Agent 的指令、任务锚点和 JSON 字段说明，使正确的 session 占比表述不再被要求删去。文本修订模式 NONE、缺失查询路由、原预算和错误日志均未改动。

这是针对常见英文措辞、来源及方向的检查，不是通用自然语言推理器。没有新增 Agent、评审模型或调用阶段，也没有硬编码 C41、YouTube 或期望数值。

## 实际状态及成本

| 项目 | 本次 | 上次文本修订运行 |
| --- | ---: | ---: |
| 原始状态 | failed_checks | failed_checks |
| Gold | 9/9 | 9/9 |
| 报告检查 | failed | failed |
| 工具调用 | 3/15 | 4/15 |
| 模型请求 | 6 | 7 |
| 输入 tokens | 62,960 | 72,742 |
| 输出 tokens | 1,789 | 2,182 |
| 总 tokens | 64,749 | 74,924 |
| Agent 耗时 | 48.69 秒 | 33.68 秒 |
| 批次墙钟耗时 | 62.98 秒 | 47.95 秒 |

本次请求响应较慢；较少的工具或 tokens 不保证单次耗时更短。未估算货币费用。

实际结构化结论仍为 `mix_shift / session_source=YouTube`，异常 true，用户“某渠道自身转化变差”的假设 rejected，总体三个数值全部匹配 gold。最后一次原始模型 JSON 存在，但报告检查未通过，因此不是 completed。

## 已通过与剩余检查

最后答复中的 `increased its share of sessions` 已通过新检查：分母为 sessions，当前 YouTube 权重约 36.5311%，八周基线约 12.4517%，上升方向与查询一致；自身转化率约 12.0073%，接近基线约 12.0009%。代码报告同时区分约 18.3924% 的 purchase session 占比，不与流量权重互换。

唯一剩余错误是模型在两次文本修订后仍使用 `dominant channel`，最后的 conclusion 和 hypothesis explanation 均含该词。它触发原有“排名/贡献说明由代码生成”的规则，不是 session 占比错误，也不是再次混淆两种分母。该规则没有在本次任务中放宽。

原始首轮查询只有 get_schema、overall conversion、session_source conversion，均成功。请求 1–3 各执行一次工具，请求 4 返回首轮 JSON；请求 5、6 为原 Agent 两次文本修订，工具调用均为 0。两次实际修订均为 required_queries=[]、revision_tool_mode=NONE。最终失败后另保存一条未执行反馈，因此共 3 条反馈记录，不代表执行了 3 次修订。

## 测试与保留证据

完整 **68 项离线测试通过**（37.857 秒），最终措辞的定向测试另通过 1 项（4.186 秒），均无模型调用。测试覆盖正确的 session 分母及来源方向、错误来源/反向变化、否定方向、“稳定”与明显变化冲突、两种分母混淆、分母含糊，以及独立报告验收。

对上次保存的正确 session 占比表述进行了内存中的只读重验，现可通过并正常渲染；没有写回旧目录，也没有以该离线检查代替本次完整运行。

6 次请求全部正常返回，request ID 与用量齐全，逐请求汇总与 result、batch_case 和 summary 一致。无 SQL/工具错误、HTTP 错误、超时、取消、预算停止或未知用量。课程模型、low、每例 600 秒、单请求 120 秒、无重试及其余限制保持不变。

执行前后源码哈希一致，原批跑、查询、评分和日志源码未改。旧运行产物保持不变，本批记录未包含项目密钥。`manifest.json` 保存执行代码哈希；`verification.json` 保存检查、原始产物哈希及前后对照。父进程日志为相邻文件 `../session_share_validation_20261117_01_console.log`。未提交或推送。

本次为单个训练案例的一次运行，不是稳定性估计或完整语义评分。
