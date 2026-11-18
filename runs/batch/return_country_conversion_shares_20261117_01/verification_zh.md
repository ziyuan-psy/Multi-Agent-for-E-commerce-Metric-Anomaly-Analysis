# C01 country 校验与 C41 两种占比：单次串行运行记录

按指定顺序 **C01、C41**，每例启动一个独立进程、执行一次。完整验收 **1/2**：C01 通过；C41 未通过。批次退出码 1。没有自动重跑，没有把停止前的正确草稿记成 completed，也没有修改旧运行记录。

## 本次代码范围

- C01：把退货率主因检查整理为调查阶段与报告阶段共用的 `return_evidence_errors`。选择 country 时必须存在对应国家查询及有效成员，并验证 rate/mix 机制；国家自身率变化不能误称为 mix_shift。若已有品类 rate increase 比国家投影更集中，要求保留品类主因。规则使用查询中的成员和效应，不硬编码 C01、Jeans 或 China。合成测试保留真实国家 mix_shift 的可接受路径。
- C41：新增代码填充的 `purchase_session_share`，与已有 `traffic_weight` 分列。前者为某渠道 purchase sessions / 全部 purchase sessions，后者为某渠道 sessions / 全部 sessions。当前、上周、八周基线分别由现有查询计数计算，不增加 SQL 或模型调用。
- C41 报告段落由代码明确写出两种分母；模型说明只描述渠道自身转化率行为，新增对 share/weight/proportion 文案的检查，避免用分子占比替换流量分母权重。运行发现该新增错误提示与旧工具动作门控发生了未覆盖的交互，详见下文，当前仍未解决。

执行源码仅 `single_agent.py` 与 `reporting.py` 改动。原批跑脚本、查询工具、评分器、课程模型、low、每例 600 秒总时限、单请求 120 秒、无重试、15 次工具、18 次模型和请求间检查的 120,000 观测 token 预算均保持不变。Agent 原同一会话内最多两次反馈修订保留；批跑层不增加修复或重跑。

## 实际状态与用量

| Case | 原始状态 | Gold | 报告检查 | 工具 | 模型请求 | 输入 tokens | 输出 tokens | 总 tokens | Agent 耗时（秒） |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C01 | completed | 9/9 | passed | 3 | 4 | 39,730 | 960 | 40,690 | 13.21 |
| C41 | stopped | 9/9（保留草稿） | failed | 8 | 10 | 123,487 | 1,783 | 125,270 | 24.98 |
| 合计 | — | — | — | 11 | 14 | 163,217 | 2,743 | 165,960 | 38.19 |

批次墙钟耗时 **67.64 秒**，包含子进程启动、导入及执行后评分。表内耗时为 Agent 自身记录。

C01 实际选择 `category_return_spike / category=Jeans`，总体与品类查询后直接通过，没有反馈修订，也没有选择 country。本次现场执行未触发 country 回退路径；该漏洞由合成测试和对旧错误结果的只读重验验证。旧 C01 的 `mix_shift / country=China` 现会被运行校验及独立报告检查拒绝，旧记录保持原样。

## C41 停止原因与仍未通过的报告

停止前保留的结构化预测为 `mix_shift / session_source=YouTube`，显式用户假设 rejected，总体三个数值匹配 gold，因此现有评分器给出 9/9。但是最后一次修订没有生成新的最终答复，原始状态为 **stopped**、运行检查为 `BudgetExceeded: Model-call or observed-token budget reached.`，完整验收 false。

原始查询顺序为 schema、overall、一次被拒绝的 run_sql、session_source、重复 overall、重复 session_source、再次 overall、run_sql。Q3 因“Only one SELECT/CTE statement is allowed”被拒绝，按原规则占一次工具额度；其余查询正常。首轮已有 Q2 overall 和 Q4 session_source 的完整数据。

新错误提示包含 `In conclusion and hypothesis evidence ...`。旧 `evidence_tool_required` 只判断错误文本是否含 `evidence` 或 `investigat`，因此将措辞问题误判为需要补查，并在两次反馈中追加“执行缺失的 get_conversion_rates 视图”。这导致完整数据被重复查询。此处联动问题由本次修改引入；离线测试验证了文案检查和占比公式，但没有覆盖它与工具动作门控的交互。

模型在修订后仍使用 share/contribution/ranking 表述，独立报告检查继续失败。累计 125,270 tokens 后，下一次模型调用前触发原有 120,000 观测 token 门槛。它不是 HTTP 错误、600 秒超时、15 次工具用尽或 18 次模型调用用尽；门槛按原实现于请求之间检查，因此最后一次已返回请求可使累计数超过门槛。

代码填充的 C41 报告数字已明确区分：

| YouTube 指标 | 当前 | 上周 | 八周基线 |
| --- | ---: | ---: | ---: |
| session 流量权重 | 36.5311% | 12.3972% | 12.4517% |
| purchase session 占比 | 18.3924% | 5.2467% | 5.2728% |
| 渠道自身转化率 | 12.0073% | 12.0072% | 12.0009% |

报告的 38 条代码事实采用分别标注的指标和单位，但不因此声称整份报告验收通过。当前报告中的不合规模型说明被原渲染机制隐藏；其原始内容保存在 result/events 中。没有在这次运行后继续改动执行代码或追加模型请求。

## 测试与记录保留

执行前完整 **66 项离线测试通过**（28.278 秒）；随后针对最终报告格式的 1 项测试通过（5.319 秒），均无模型调用。旧 C01 错误结果已在内存中只读检查，未重新评分写回旧目录。两个数据库通过原只读配置预检查，未调用模型或分析工具。

14 次 API 请求均正常返回，request ID 与用量齐全，逐请求汇总与 result、batch_case 和 summary 一致。没有 HTTP 错误、超时、取消或未知用量。原始状态和 gold/report 验收分别保留。

`manifest.json` 保存执行代码哈希与顺序；`verification.json` 保存当前验证、C41 提示交互诊断及原始产物哈希。父进程日志为相邻文件 `../return_country_conversion_shares_20261117_01_console.log`。旧批次文件哈希未变，本批记录未包含项目密钥。未提交或推送。

本次为两个训练案例各执行一次的结果，不是稳定性估计；报告检查仍为定向一致性检查，不是完整语义评分。
