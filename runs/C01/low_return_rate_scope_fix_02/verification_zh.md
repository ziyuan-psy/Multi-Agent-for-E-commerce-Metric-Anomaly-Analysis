# C01 全站退货率目标、查询与正式评分验收

最终运行目录：`runs/C01/low_return_rate_scope_fix_02`。

原始状态 **completed**、`checks=[]`；正式评分器 **gold 9/9**；独立报告一致性 **通过**。本次是全站退货率任务的实际完整运行，不是离线重验后把旧收入报告改判为通过。

| 项目 | 最终完整运行 |
| --- | ---: |
| 工具调用 | 4 / 15 |
| 模型请求 | 6 |
| 输入 token | 73,222 |
| 输出 token | 913 |
| 总 token | 74,135 |
| 分析耗时 | 16.85 秒 |
| SQL 执行错误 / HTTP 错误 / 超时 | 0 / 0 / 0 |

## 变更与实际运行

- 从原问题中的字典指标词和国家名确定目标；没有国家即全站。本例固定 metric=return_rate、country=null。原生 schema 固定指标，退货率路径只开放 schema、绑定原范围的 get_return_rates 和通用只读 SQL；收入/session 工具不可用。
- get_return_rates 支持 overall/category/country 视图。一次调用执行一条代码 SQL，三种视图均固定原人口范围：Returned 项数 / 非 Cancelled 项数，按 item 创建周分组；基线是此前八周每周比率均值，不是八周合并比率。代码补齐零观测周的计数网格，未定义的比率保留为缺失。
- 总体返回规范 headline 列；品类计算 rate/mix effect 并提供观察到的同方向成员；国家视图用于排除单一国家解释。总体绑定按原指标选择，不会被后续收入查询覆盖。
- 运行和离线报告验收共同核对原问题指标、总体国家范围和退货率拆分范围；全站变成美国收入的旧报告在只读重放中被新检查拒绝，原文件未被改写。
- 正式评分器按 gold 同时兼容 absolute-only、relative-only 或 combined 容差。本例使用 gold 原有 absolute=0.005，gold 文件未修改。正式 evaluate_case.py 已成功生成 gold_check.json 和 evaluation.md，不再是补充手动分数。

## 已核对证据

全站当前退货率 **10.8841%**，对比期 **7.8371%**，八周均值 **8.2226%**。当前 Returned 项 **341**、非 Cancelled 项 **3,133**；对比为 **254 / 3,241**。
Jeans 当前退货率 **45.0893%**、对比 **6.3348%**、八周均值 **7.2468%**，其品类 rate/mix effect 指向 Jeans。
模型原始输出保持 return_rate、anomaly_exists=true、category_return_spike、category=Jeans，且无明确用户假设时为空 hypothesis/evidence 与 not_applicable。代码只绑定三项 headline 数值和生成事实表，未覆盖模型分类字段。
实际调用为 schema + 三个退货率视图，共四次。返回总体 1 行、品类 26 行、国家 12 行，无截断。三个视图的当前/对比/基线分子分母相互对齐；另用独立按周 SQL 核对全站和 Jeans 的八周比率均值。报告 117 项事实全部为退货率百分比、Returned 计数和非 Cancelled 计数，没有收入数字或虚构币种。

第一次草稿使用了被禁止的排名措辞，原有同 Agent 反馈进行了一次纯文本修订，没有新增查询；最终报告通过全部目标/范围和内部事实检查。六个请求完整返回、保存 request ID，逐次用量之和与 stats 一致。56 项离线测试通过。

## 保留的其他记录与用量

开始时另有一次模型调用在 get_return_rates 进入实际查询前停止：新增 target 变量与旧 token 统计循环同名，被覆盖为字符串。修正为 usage_field 后才完成本轮。失败记录保留在 `runs/C01/low_return_rate_scope_01`，原始状态 stopped、无预测、正式 gold 为 N/A；记录 1 次已执行工具，另一次模型请求的工具在进入 QueryTools 前抛出 TypeError，不能记为成功执行。该次有 2 个模型请求，14,465 reported tokens、7.29 秒，没有 HTTP 错误或 SQL 执行错误。
本次两个模型启动共 **88,600 reported tokens**：中断 14,465 + 最终完整运行 74,135。此前用户请求的覆盖运行 100,291 tokens 不计入本次。旧覆盖的 completed/补充 1/9 记录和本次 stopped 记录均按哈希确认未改写。

保留课程模型、low、600 秒总时限、单请求 120 秒、零自动重试、16,384 输出上限、15 工具/18 模型请求/120,000 观测 token 预算，以及原错误日志和原有最多两次同 Agent 修订。没有第二个 Agent 或新增依赖。预检另外执行了三个只读 SQL，零模型调用；表中四次工具只统计 Agent 实际运行。耗时来自 stats.seconds，不含导入、数据准备和离线验收。

本次属于最小字典词/国家名目标解析与针对性报告校验，不是通用自然语言语义判定。密钥扫描、源码和原始结果哈希均通过。未 commit 或 push。
