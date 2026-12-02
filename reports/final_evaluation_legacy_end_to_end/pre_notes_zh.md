# 最终 evaluation：pre 可用内容

## 1. 数据、异常定义和评测协议

- 冻结版本：`7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`，没有修改系统代码或提示词。
- 采用已有 17 个 holdout cases：14 个真实异常、3 个无异常 controls。三种方法各运行一次，共 51 次；没有删样本、手动重跑或根据结果调参。
- 固定 SQL playbook 不使用 LLM；single agent 是 Investigator；two agents 是 Investigator + Verifier。三种方法共享输入快照、公开问题和 15 次工具调用上限。
- 异常定义：`abs(当前完整周 KPI / 此前八个完整周 KPI 的均值 - 1) > 5%`。比率指标先计算每周比率，再平均；WoW 不用于决定是否异常。
- 标签来自受控 synthetic injections 和 SQL 计算、自检，不是把所有 injection 都标为异常。Gold 只供 solver 退出后的离线评分使用。
- 保留原来的内部修订机制：single 最多修订两次，two-agent 最多一次。这次比较完整系统，不独立识别 Verifier 的因果效果。

## 2. 可以直接放进 slides 的主表

| 指标 | 固定 SQL | 单 agent | 双 agent |
| --- | --- | --- | --- |
| 可用答案 | 4/17（23.5%） | 10/17（58.8%） | 6/17（35.3%） |
| 完整通过 | 2/17（11.8%） | 3/17（17.6%） | 3/17（17.6%） |
| 端到端 anomaly recall | 3/14（21.4%） | 6/14（42.9%） | 5/14（35.7%） |
| 原因类型 + driver 全对 | 2/14（14.3%） | 5/14（35.7%） | 5/14（35.7%） |
| 每 case 平均耗时，含进程初始化 | 2.5 秒 | 31.2 秒 | 35.2 秒 |
| 全部记录的 tokens，含失败及 Verifier | 0 | 963,938 | 920,028 |

“可用答案”要求进程成功、状态 completed、报告检查通过。“完整通过”还要求原有 9 个 gold 字段全对。未通过交付条件的案例单列为 U，不是当作无异常，也不是从分母删掉。

### 误报与漏报要连同未完成一起呈现

| 检测结果 | 固定 SQL | 单 agent | 双 agent |
| --- | --- | --- | --- |
| TP / FP / FN / TN | 3 / 0 / 1 / 0 | 6 / 1 / 2 / 1 | 5 / 0 / 1 / 0 |
| 真实异常但未交付 U+ | 10 | 6 | 8 |
| 无异常但未交付 U− | 3 | 1 | 3 |

**不能说双 agent 已证明误报率更低。** 它在 3 个无异常 controls 上都没有交付有效答案；固定 SQL 同样如此。仅对已回答的无异常 cases 计算误报率，单 agent 是 1/2，其余两种是 N/A。全体 controls 上观察到的已交付误报计数分别为 0/3、1/3、0/3，必须同时显示未完成数。

**本次结果没有显示双 agent 的整体优势。** 两个 agent 系统完整通过率相同；双 agent 可用答案较少、平均耗时较长。它的总 tokens 略少，但修订轮数、提示词和检查规则也不同，不能推广成“增加 Verifier 会降低成本”。未获得课程实际费率，因此不虚构美元费用。

## 3. 用实际 evaluation traces 解释案例

| 案例 | 观察到的行为 | 可以支持的解释 |
| --- | --- | --- |
| C49：误报 | 用户先提 Belgium 退货率上涨，再问 site-wide 是否异常。单 agent 按 Belgium 计算，报告当前退货率 33.33%；site-wide gold 是 8.46%，且不异常。 | 问题中的局部事实污染了目标 population。报告可与 SQL 内部一致，但仍然答错问题。双 agent 该案 failed_checks，属于未交付，不算正确识别无异常。 |
| C33：漏报 | Gold 是发货耗时异常：当前 1.7583 天，基线 1.501836 天。固定 SQL 和单 agent 却按订单数 488 对比基线 489.75，交付“无异常”；双 agent failed_checks。 | 主要问题是目标指标识别，不能把它解释成 5% 阈值本身失效。 |
| C12：一次有帮助的审查 | Verifier 指出只有渠道收入不足以证明 traffic drop，要求补 `get_sessions`；补查后的双 agent 完整通过，单 agent 未通过。 | 可以展示缺少证据 → 请求补查 → 新 SQL → 最终检查通过的真实执行链。不能单凭此例断言整体效果提升来自 Verifier。 |
| C39：配对中的反例 | 单 agent 完整通过；双 agent 把 `country_cancel_spike` 判成 `mix_shift`，Verifier 两次给 pass，但程序校验拦住了结果。 | 独立评审也会遗漏机制错误。这个反例要与 C12 一起展示。 |

原始证据：

- [C49 单 agent 结果](../../runs/final_holdout_20261130/single_agent/C49/result.json) 与 [gold 对照](../../runs/final_holdout_20261130/single_agent/C49/gold_check.json)。
- [C33 单 agent 的 gold 对照](../../runs/final_holdout_20261130/single_agent/C33/gold_check.json)。
- [C12 双 agent 的完整事件链](../../runs/final_holdout_20261130/multi_agent/C12/events.json) 与 [SQL 结果](../../runs/final_holdout_20261130/multi_agent/C12/queries.json)。
- [C39 双 agent 结果和评审](../../runs/final_holdout_20261130/multi_agent/C39/result.json) 与 [handoff](../../runs/final_holdout_20261130/multi_agent/C39/handoff.md)。

## 4. 回应教授反馈时的边界

异常定义、标签来源、误报、漏报和未完成数量已经在此次 evaluation 中明确报告。证据一致性检查只覆盖已有的指标、范围和报告校验，不等于完整语义正确性；SQL 成功执行也不等于回答了正确问题。

Guardrails 和不确定时的行为可用现有架构及上述真实 traces 解释：只读 SQL、外部访问与私有列限制、预算上限、未通过检查时保留 failed_checks 和 handoff。此次没有额外做攻击或 guardrail 实验，不将这些结果称为对抗安全评测或经过校准的不确定性评测。

17 个 synthetic cases、仅 3 个无异常 controls、每 case 一次运行，不能用于声称统计显著提升、运行稳定性或真实业务泛化能力。

## 可直接用于英文汇报的一段话

> On 17 held-out cases, both agent systems fully passed three cases. The verifier helped request missing evidence in C12, but the two-agent system did not improve overall performance in this run. We observed failures in question scope, target metrics, mechanism selection, and unresolved checks. We therefore report false alarms and missed anomalies alongside undelivered answers, and do not count abstention as correct no-anomaly detection.

更多指标见 [metrics_table.md](metrics_table.md)，逐例记录见 [case_table.md](case_table.md)，完整失败分析见 [failure_analysis.md](failure_analysis.md)。
