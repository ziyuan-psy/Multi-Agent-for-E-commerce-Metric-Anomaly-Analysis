# C01 单次完整覆盖运行验收

运行目录：`runs/C01/coverage_e43ace4b`。代码版本：`53283b2b833d3653d6cdeb073d78a2110499ec0b`。分支：`feature/single-agent-evaluation`。

原始运行状态为 **completed**、`checks=[]`，但 **C01 验收未通过**：模型将全站退货率问题改成了美国收入问题。正式评分器报错；按 gold 指定容差补充离线核对，九项仅 **1/9** 通过。不能把 completed 或报告内部一致性通过当作回答了原问题。

| 项目 | 实际记录 |
| --- | ---: |
| 原始状态 | completed |
| 正式评分器 | KeyError: relative，未完成评分 |
| 补充离线 gold 核对 | 1/9 |
| 工具调用 | 5 / 15 |
| 模型请求 | 8 |
| 输入 token | 95,634 |
| 输出 token | 4,657 |
| 总 token | 100,291 |
| 分析耗时 | 46.37 秒 |
| SQL 执行错误 / HTTP 错误 / 超时 | 0 / 0 / 0 |
| 报告内部一致性 | 通过 |
| 原问题目标一致性 | 未通过 |

保留课程模型、low、600 秒总时限、单请求 120 秒、零自动重试、输出上限 16,384、15 工具/18 模型请求/120,000 观测 token 预算和错误日志。只完整运行一次，原有同 Agent 两次修订全部计入统计。八个模型请求均完整返回并保留 request ID，用量相加与 stats 一致。分析耗时不含导入、数据准备和离线验收。

## 正式评分器异常与补充核对

C01 的 gold 容差为 `absolute: 0.005`；通用入口调用的 compare_c06_effort.assess 固定读取 `tolerance["relative"]`，触发 KeyError，未生成正式 gold_check.json。异常记录在 evaluator_failure.json。没有修改正式评分器，也没有伪称正式评分成功。

另存 `compare_gold_absolute.py`，使用相同九项字段和原有空假设兼容规则，数字按 gold 指定绝对容差 0.005 比较，结果保存为 manual_gold_check.json 和 manual_evaluation.md。该脚本不调用模型，不修改原始 result/report/queries。唯一通过字段是无假设 verdict。

| 字段 | 实际输出 | Gold | 通过 |
| --- | --- | --- | --- |
| metric | revenue | return_rate | False |
| anomaly_exists | False | True | False |
| baseline_8p_mean | 41619.68625000006 | 0.082226 | False |
| comparison_period_value | 42195.440000000046 | 0.078371 | False |
| current_period_value | 41544.52000000005 | 0.108841 | False |
| root_cause_type | no_anomaly | category_return_spike | False |
| main_driver.dimension | None | category | False |
| main_driver.value | None | Jeans | False |
| hypothesis_check.verdict | not_applicable | None | True |

## 原问题偏离的证据链

1. 原问题是全站退货率，未指定国家。Q2 首先自行加了 United States 过滤，只返回每周 return_rate，未提供绑定器所需 current_value、comparison_value、baseline_8p_mean 别名。
2. Q3 查询了全站品类退货信号，Jeans 已显示明显上升，但分母用了 COUNT(*)，没有排除 Cancelled；基线也使用汇总比率而非每周比率均值，不能直接视为正确的 C01 证据。
3. 缺失 headline 后，通用反馈推荐了 get_revenue。模型调用美国收入和 session 工具；第二次反馈又将美国收入的异常检查称为 Verified target REVENUE。
4. 最终原始模型把 metric 改成 revenue，并返回 no_anomaly、main_driver=null。绑定器和运行校验接受了这些收入数字，未强制保持原始退货率指标和全站范围。
5. 报告检查只确认了该收入报告与其查询、单位及日历/渠道段落的一致性，因而通过；它未验证报告指标和人口范围是否仍回答原问题。这是范围缺口，不能作为本案例成功结论。

Gold 要求 return_rate、异常存在、category_return_spike、category=Jeans。当前退货率约 10.8841%，对比 7.8371%，八周均值 8.2226%。这些是运行结束后从 gold 读取的对照，不是 Agent 最终查证并报告的结果。不能进一步断言实际产品质量问题。

Agent、正式评分器、配置和测试均未修改，源代码哈希与启动前一致；原始模型字段没有被覆盖。此前通过的 51 项测试代码哈希未变，因此没有重复运行测试。本次只新增运行记录、独立离线核对脚本与覆盖说明，未额外调用模型。密钥扫描通过。未 commit 或 push。
