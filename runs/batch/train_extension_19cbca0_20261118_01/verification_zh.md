# 六例 train 扩展对照：19cbca0

代码提交：19cbca03bf53aee2f3989cdbff6e38621414bfee；分支 feature/single-agent-evaluation。按 C04、C10、C14、C23、C30、C44 的顺序，每例先 SQL playbook、再单 Agent，十二次求解严格串行。每种方法每例仅执行一次，没有修改代码、自动修复或整例重跑。

**两种方法均完整通过 5/6。失败不同：C04 SQL playbook stopped、无预测；C23 单 Agent failed_checks、gold 6/9。**

| Case | 方法 | 实际状态 | Gold | 报告 | 工具 | 模型请求 | 输入 token | 输出 token | 总 token | 求解秒 | 进程秒 |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C04 | SQL playbook | stopped | N/A（无答案） | failed | 4 | 0 | 0 | 0 | 0 | 0.43 | 3.43 |
| C04 | 单 Agent | completed | 9/9 | passed | 4 | 6 | 63,994 | 2,143 | 66,137 | 24.87 | 47.25 |
| C10 | SQL playbook | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.66 | 3.37 |
| C10 | 单 Agent | completed | 9/9 | passed | 3 | 4 | 39,108 | 1,103 | 40,211 | 13.95 | 29.25 |
| C14 | SQL playbook | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.62 | 3.21 |
| C14 | 单 Agent | completed | 9/9 | passed | 3 | 5 | 50,826 | 1,499 | 52,325 | 18.32 | 43.65 |
| C23 | SQL playbook | completed | 9/9 | passed | 6 | 0 | 0 | 0 | 0 | 0.83 | 4.52 |
| C23 | 单 Agent | failed_checks | 6/9 | failed | 3 | 6 | 63,535 | 2,974 | 66,509 | 27.27 | 48.22 |
| C30 | SQL playbook | completed | 9/9 | passed | 7 | 0 | 0 | 0 | 0 | 0.83 | 3.98 |
| C30 | 单 Agent | completed | 9/9 | passed | 6 | 9 | 120,108 | 2,442 | 122,550 | 25.88 | 46.33 |
| C44 | SQL playbook | completed | 9/9 | passed | 4 | 0 | 0 | 0 | 0 | 0.75 | 4.40 |
| C44 | 单 Agent | completed | 9/9 | passed | 3 | 4 | 37,217 | 930 | 38,147 | 12.20 | 32.27 |

## 汇总

| 方法 | completed | Gold 9/9 | 报告通过 | 完整通过 | 工具 | 模型请求 | 输入 token | 输出 token | 总 token | 求解秒 | 进程秒 |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sql_playbook | 5/6 | 5/6 | 5/6 | 5/6 | 33 | 0 | 0 | 0 | 0 | 4.12 | 22.91 |
| single_agent | 5/6 | 5/6 | 5/6 | 5/6 | 22 | 34 | 374,788 | 11,091 | 385,879 | 122.49 | 246.97 |

整组墙钟耗时 273.74 秒，包含十二次进程启动和评分，不含数据恢复准备。表中求解秒使用原程序 stats.seconds；进程秒另外计入导入/初始化与报告写出。两种时间口径不得混用。

## 失败分类

1. **C04 / SQL playbook：问题理解与假设识别缺口。** 原问题为 The US return rate looks high this week. What is causing it?。固定解析器将普通追问 What is causing it? 当作显式假设，随后因没有对应假设规则抛出 ValueError。schema 与三次 SQL 全部成功；程序在返回预测前停止，因此 gold 为 N/A，报告因没有有效预测而失败。单 Agent 正确返回空假设和 not_applicable，并完成 gold 9/9。

2. **C23 / 单 Agent：证据规划遗漏、补查路由限制和归因错误。** 只执行 schema、渠道收入和渠道 session，没有收入分解。orders held up 未被 orders_stable_question 识别，首次反馈 required_queries=[]，第一次修订禁用工具；第二次修订允许补查渠道 session，但仍未补查分解。最终选择 channel_traffic_drop / traffic_source / Search，而实际查询中的 Adwords 会话数仅较八周基线下降约 0.46%，不支持流量下降机制。Playbook 的分解显示订单约 -0.41%、每单件数约 -12.90%、单价约 -0.005%，对应 aov_drop_basket_size / revenue_decomposition / units_per_order。主因类型、维度、值三项不匹配，故 gold 6/9。报告假设证据还含当前规则禁止的渠道贡献措辞；这个文本问题不能解释或掩盖结构化归因错误。最后保存的反馈不代表又执行了一次修订。

两例失败都不是 HTTP、超时、SQL 错误或调用预算耗尽。C23 单 Agent 只用了三次工具，距离十五次上限仍有余量；未执行第四个草稿或整例重跑。分类细节与证据文件索引见 failure_analysis.json。

## 设置与验收边界

课程模型保持 @30875-fall26-openai/gpt-5-nano，reasoning_effort=low；单例总时限 600 秒、工具上限 15、请求超时 120 秒、num_retries=0、既有请求错误日志及最多两次同次会话反馈修订均保持不变。Playbook 没有模型请求或 token 消耗。

共 34 次模型请求全部正常返回，request ID、耗时和 usage 完整，token 与结果一致；没有 HTTP 错误、超时或未返回用量。43 次 SQL 全部成功且没有截断。每个子进程的 gold/隐藏配置读取审计均为零；playbook 网络及模型导入审计也均为零。父进程只在每次求解退出后使用现有评分器读取对应 train gold，未读取 test gold 或运行 test 集。

六个 train 数据库由现有 delta/load_snapshot 脚本恢复，每例 23 项完整性检查均通过。代码与数据库在求解前后哈希一致，运行源码仍为已提交的 19cbca0；本次提交仅归档运行记录、失败分析和阶段性报告，原始结果与日志保持不变。

本轮互有胜负：单 Agent 在 C04 的问题理解上有收益，playbook 在 C23 的机制证据完整性上更稳，双方端到端通过率相同。单 Agent 使用工具更少，但 token 和耗时更高。这六例仍是 train 开发对照，每例一次，不能作为留出测试或稳定性估计，也不能单独证明 ReAct 架构的普遍优势。
