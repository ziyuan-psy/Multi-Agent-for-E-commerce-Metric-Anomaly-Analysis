# TheLook 异动分析合成数据集 + gold 输出

[English](README.md) | 中文

**最终 evaluation：**[结果、评分口径与离线复现](reports/final_evaluation/README.md) ·
[pre 结果表](reports/final_evaluation/pre_results_table.md) ·
[原始端到端结果](reports/final_evaluation_legacy_end_to_end/README.md)。

本数据集用于 *An Agent for E-commerce Metric Anomaly Analysis* 的评测。它沿用 BigQuery
`bigquery-public-data.thelook_ecommerce` 中 7 张表的 schema，生成本地 CSV 数据集，注入 **11 种异动类型 × 5 个 case = 55 个 case**，
并通过 SQL 自动生成 gold 输出（结论 + 详细 markdown 表格 + SQL + SQL 结果 + 结构化标签）。
所有 case **按异动类型分层，以 70 / 30 划分为 train / test**（38 个 train，17 个 test）。

> 注：数据、配置、问题和 gold 输出均为英文；本文件仅是 README 的中文版本。

## 为什么不直接导出 thelook 原始数据

异常规则是「与近 8 期均值相比，变化超过 5%」。在 thelook 原始数据上，这条规则几乎每周都会触发：

- 2026-05 到 2026-10 全站订单量每周增长约 3–5%，最后两周大约翻倍（数据生成器的尾部效应），
  因此本周天然比 8 周均值高 15% 以上。
- 单个国家（如巴西）每周只卖出几百件商品，价格又非常分散，仅噪声就会超过 ±5%。

这样既无法构造「无异常」对照，注入的异动也会和自然噪声混在一起。因此本数据集**保留 thelook 的 schema、真实维度表和业务规则**，
**重新生成低噪声的事实表**，然后再注入异动：

| 来自真实 thelook | 重新生成（合成） |
|---|---|
| `products`（576 个真实商品：36 个 department × category 组合各 16 个，用 FARM_FINGERPRINT 抽样） | `orders` / `order_items` / `inventory_items` / `events` |
| `distribution_centers`（10 个） | `users`（姓名 / 城市 / 邮编按真实 thelook 分布抽取） |
| 国家占比、获客渠道占比、品类销售结构、每单件数分布、取消率 / 退货率、发货 / 送达时长 | 16 周（2026-W30 ~ W45），每周约 2,400 单 |

低噪声生成方式：按关键维度排序后，用黄金分割低差异序列分配类别属性（每个切片的占比几乎精确），
并在每个（周 × 国家 × 渠道）单元格内，用同品类相邻价位的商品平衡价格。详见 `gold/base_noise_report.md`：
在没有事件的周里，全站及大国的收入 / 订单 / 会话 / 转化率 / 发货时长通常都在 8 周均值的 ±2% 以内。

所有数据、配置、问题和 gold 输出都是英文。（thelook 中部分城市名和品牌名含带重音的拉丁字母，如 São Paulo；
巴西在 thelook 中拼作 `Brasil`。）

## 目录结构

```
anomaly_dataset/
├── config/
│   ├── metric_dictionary.yaml   # 指标定义 + 异常规则 + 归因方法 + 术语表（agent 可见）
│   ├── business_calendar.yaml   # 本周 / 上周 / 基线周、日历事件、已知规律（agent 可见）
│   ├── cases_train.yaml         # 38 个 train case：问题 + 注入 + gold 规格（隐藏标签，绝不能给 agent）
│   └── cases_test.yaml          # 17 个 test case，格式相同（隐藏；开发 agent 期间不要打开）
├── reference/                   # 从 BigQuery 拉取的真实维度表 / 分布
├── scripts/
│   ├── synth.py                 # 生成底座 + 8 个注入算子（保持 7 张表之间的引用完整性）
│   ├── build_cases.py           # 构建底座、每个 case 的 snapshot、gold、划分文件，并自检
│   ├── load_snapshot.py         # CSV <-> DuckDB（固定 schema）
│   ├── delta.py                 # 把 snapshot 打包成底座 + 差异（data/packed）/ 再还原
│   └── check_integrity.py       # 23 项完整性检查（外键 / 状态 / 时间戳 ...）
├── data/
│   ├── packed/                  # 存入 git（约 25 MB）：base/*.csv.gz + deltas/snapshot_XX/（相对底座新增 / 删除的行）
│   ├── base/*.csv               # 未注入的干净底座（仅供检查；不在 git 中，由 unpack 还原）
│   └── snapshots/snapshot_XX/*.csv.gz   # case CXX 交给 agent 的 7 表 snapshot（不在 git 中，由 unpack 还原）
└── gold/
    ├── train/                   # 38 个 train case 的全部 gold（搭建 agent 时可以随意查看）
    │   ├── cases/CXX.yaml / CXX.md  # 每个 case 的 gold（结构化 + 可读版）
    │   ├── gold_cases.jsonl     # gold 记录（供评测器使用）
    │   ├── cases_public.jsonl   # 只含 case_id / snapshot_id / split / question（可以给 agent）
    │   ├── summary.md           # 每个 case 一行
    │   └── validation_report.md # 每个 case 的自检结果
    ├── test/                    # 17 个 test case，结构同上（留出集：只在最终评测时打开）
    ├── split.md                 # 每种异动类型下哪些 case id 属于 train / test
    └── base_noise_report.md     # 干净底座的自然噪声
```

## 快速开始

> **git 仓库中不存放完整的 snapshot**（约 1.3 GB），而是存放 `data/packed/`（约 25 MB）：压缩后的底座，以及每个
> snapshot 相对底座的差异行。clone 之后运行一次 `py scripts/delta.py unpack`（约 1 分钟），即可还原 `data/base/` 和全部
> 55 个 `data/snapshots/`，还原结果与构建脚本生成的文件逐字节一致。也可以用 `py scripts/build_cases.py` 从头重新生成。

```bash
py -m pip install duckdb pandas pyyaml
py scripts/delta.py unpack         # clone 后：从 data/packed 还原 data/base + 55 个 snapshot
py scripts/delta.py unpack snapshot_06   # 只还原指定的 snapshot
py scripts/build_cases.py          # 约 6 分钟：底座 + 55 个 snapshot + gold + 划分 + 自检（全部通过则 exit 0）
py scripts/build_cases.py --only C06 C12   # 只重建指定 case
py scripts/check_integrity.py      # 完整性检查
py scripts/load_snapshot.py data/snapshots/snapshot_06 --to-duckdb snap06.duckdb   # 给 agent 用的只读数据库
```

Agent 端只读访问：`duckdb.connect("snap06.duckdb", read_only=True)`。Snapshot 的 CSV 是 gzip 压缩的，DuckDB /
pandas 可以直接读取。如需普通 CSV，运行 `py scripts/build_cases.py --plain`。每个 snapshot 约 22 MB（55 个合计约 1.2 GB）。

## 时间约定

- Snapshot 日期为 2026-11-09（周一）。**本周 = current_period = last_week = 2026-W45（11-02 ~ 11-08）**；
  **上周 = comparison_period = previous_week = 2026-W44**。
- 基线 = W37 ~ W44 这 8 周周值的均值；`anomaly_exists = |本周 / 8周均值 − 1| > 5%`。
- 环比变化只用于描述。W44 包含一个所有 snapshot 共有的已知日历事件：
  **中国双 11 预售，中国订单和流量 +8%**（见 business_calendar.yaml）。任何涉及中国或全站的环比都会被它「污染」——
  这是刻意设置的考点。

## 异动类型与 case

| 异动类型（root_cause_type） | 注入内容 | case | test case |
|---|---|---|---|
| `category_return_spike` | 某品类退货率被推到 30–45% | C01–C05 | C03, C05 |
| `channel_traffic_spike` | 某渠道会话数 × 1.25–3（转化率不变） | C06–C10 | C09 |
| `channel_traffic_drop` | 某渠道会话数 × 0.5–0.85（转化率不变） | C11–C15 | C12, C15 |
| `funnel_conversion_drop` | 某浏览器 20–55% 的购买会话在结账时失败 | C16–C20 | C19 |
| `aov_drop_basket_size` | 40–75% 的多件订单缩减为单件（单价保持不变） | C21–C25 | C22, C25 |
| `price_drop` | 某品类售价 × 0.2–0.45 | C26–C30 | C29 |
| `fulfillment_delay_dc` | 某配送中心发货推迟 36–96 小时 | C31–C35 | C33, C35 |
| `country_cancel_spike` | 某国家取消率被推到 30–60% | C36–C40 | C39 |
| `mix_shift` | 低转化或高转化流量 × 3.5–5（各渠道自身转化率不变；辛普森悖论） | C41–C45 | C42, C45 |
| `no_anomaly` | 不注入，或只做幅度很小 / 切片很小、仍在 ±5% 内的变化 | C46–C50 | C49 |
| `no_anomaly_calendar_effect` | 不注入：环比大跌，只是因为上周有中国预售抬高了基数 | C51–C55 | C52, C55 |

每种类型的 5 个 case 在范围（全站 / 国家 / 部门 / 渠道）、主指标（收入、订单、AOV、件数、会话、退货 / 取消 / 转化率、
发货 / 送达时长）、主要驱动成员和幅度上各不相同；其中约一半的问题带有一个假设，agent 必须给出支持或否定
（例如「是不是 Google 渠道下降导致的？」→ 否定）。每个 case 的精确数值见 `gold/<split>/summary.md`（由 SQL 计算，构建时重新生成）。

## Train / test 划分

- 按异动类型分层：6 种类型各出 2 个 test case，5 种类型各出 1 个，共 17 / 55 = 30.9% 为 test。
- train 和 test 在磁盘上完全分开：case 定义分别在 `config/cases_train.yaml` / `config/cases_test.yaml`，
  所有 gold 输出都在 `gold/train/` 或 `gold/test/` 下。除 `gold/split.md`（只有 case id）外，没有任何文件同时包含两个划分。
  每个 case 仍带有 `split: train|test` 字段，如果与所在文件不一致，构建会报错。
- 搭建 agent 期间只看 `config/cases_train.yaml` 和 `gold/train/`；`cases_test.yaml` 和 `gold/test/` 留到最终评测再打开。
- 如需在全部 55 个 case 上评测，把 `gold/train/gold_cases.jsonl` 和 `gold/test/gold_cases.jsonl` 拼接起来即可。
- `no_anomaly_calendar_effect` 的 case 没有注入，因此其 snapshot 与干净底座完全相同，区别只在问题。

## Gold 格式（每个 case）

```yaml
case_id / snapshot_id / split / anomaly_type / question
gold:
  anomaly_exists: true/false
  metric, metric_label, scope, granularity
  current_period: last_week            current_period_range: 2026-W45 (...)
  comparison_period: previous_week     comparison_period_range: 2026-W44 (...)
  current_period_value / comparison_period_value / baseline_8p_mean
  change_vs_comparison / change_vs_baseline / anomaly_threshold / direction
  expected_values: {previous, current, baseline_8p_mean, tolerance}
  root_cause_type
  main_driver: {dimension, value, current / previous / mean, contribution_share or rate / mix effect, explanation}
  hypothesis_check: {hypothesis, verdict: supported/rejected, evidence}   # 问题中带假设时
  calendar_event                                                          # 日历效应 case
  required_evidence: [...]
  uncertainty: {supported, unsupported}
expected_output: "Conclusion: ... \n\nDetailed data: (markdown tables)"
sql: [{name, purpose, query, result_md, result}]   # 主指标、周趋势、每个拆分查询
injections_hidden: [...]                            # 注入标签（仅用于评测，绝不能给 agent）
validation: [...]                                   # 自检结果
```

归因方法（与 metric_dictionary.yaml 一致）：可加指标用相对 8 周均值增量的贡献占比；比率指标用 shift-share 分解为
率效应 + 结构效应。所有 gold 数值都由 `build_cases.py` 在 snapshot CSV 上运行 DuckDB SQL 得到，没有任何手写数字。

## 自检（gold/<split>/validation_report.md）

构建时会对每个 case 自动检查：异常标记符合预期；变化值离 5% 阈值至少 1.5pp；同一主指标在干净底座上**不**异常
（异动完全来自注入）；预期驱动成员是最大贡献者且解释 >= 50%；mix case 的结构效应 >= 60%；假设检验结论符合预期；
结论中的每条事实陈述（如「单价持平」「Google 没有下降」）背后都有数值断言。构建还会断言每种异动类型至少有 5 个 case，
且每个 case 都有划分。

## Agent 能看到什么

- 可见：`data/snapshots/<snapshot_id>/`（或由它生成的 .duckdb）、`gold/<split>/cases_public.jsonl` 中的问题、
  `config/metric_dictionary.yaml`、`config/business_calendar.yaml`。
- 隐藏：`config/cases_train.yaml`、`config/cases_test.yaml`、`gold/` 下的其他所有文件、`data/base/`，以及本 README
  （它写明了 case id 区间与异动类型的对应关系，所以也不要把 case id 传给 agent）。

## 搭建与评测 agent

**每个 case 的输入：** `question`、由该 case 的 snapshot 生成的只读 DuckDB、`metric_dictionary.yaml` 和
`business_calendar.yaml`。最小工具集：`run_sql(query)`（只读连接、限制行数、返回 markdown 表）、`get_schema()`，
以及可选的 `read_config(name)`（也可以把两份配置直接放进 system prompt）。

**建议的分析步骤**（与 gold 的计算方式一一对应）：

1. 解析问题：指标、范围（全站 / 国家 / 部门 / 渠道）、期间；处理别名（Brazil = `Brasil`，Google = Search = Adwords）。
2. 计算 W37–W45 的主指标：本周、上周、8 周均值。
3. 用 `|本周 / 8周均值 − 1| > 5%` 判断 `anomaly_exists`；环比只用于描述。
4. 查业务日历：涉及中国或全站的环比会受到 W44 预售的影响。
5. 按国家、渠道、品类、浏览器、配送中心下钻：可加指标用贡献占比，比率指标用 shift-share（率效应 + 结构效应）。
6. 如果问题中带有假设，用数据给出支持 / 否定。
7. 输出结论、详细 markdown 表格，以及一段字段与 gold 对齐的 JSON：

```json
{"anomaly_exists": true, "metric": "return_rate", "current_period_value": 0.181,
 "comparison_period_value": 0.112, "baseline_8p_mean": 0.110,
 "root_cause_type": "category_return_spike",
 "main_driver": {"dimension": "category", "value": "Jeans"},
 "hypothesis_check": {"verdict": "rejected"}}
```

`root_cause_type` 应取上面 11 种类型之一（以枚举形式提供给 agent）。

**评测**（与 `gold/<split>/gold_cases.jsonl` 对比，按异动类型分别统计准确率）：

| 字段 | 判定规则 |
|---|---|
| `anomaly_exists`、`root_cause_type`、`main_driver.dimension` / `value`、`hypothesis_check.verdict` | 完全一致 |
| 本周值 / 上周值 / 8 周均值 | 在 `expected_values.tolerance` 以内 |
| 结论 + 表格 | 用 LLM-as-judge 对照 `expected_output` 和 `required_evidence` 打分 |

**train 与 test 的使用方式：**

- 开发者可以随意查看 train 的 gold（`gold/train/`、`config/cases_train.yaml`），用于错误分析、设计 prompt 和工具、
  few-shot 示例、微调数据。
- agent 绝不能看到它正在解答的 case 的 gold。如果用 train case 做 few-shot 示例，这些 case 不计入 train 分数
  （或使用 leave-one-out）。不要把 `injections_hidden` 或 `root_cause_type` 交给 agent。
- prompt 里写通用方法（如「环比涉及中国时先查业务日历再归因」），不要写针对具体 case 的答案（如「退货率异常一般是
  Jeans」）；test case 使用的是不同的驱动成员。
- train 分数会偏乐观。agent 定版后只跑一次 test，并以 test 分数作为最终结果。
- 所有 snapshot 共用同一个底座，未受注入影响的切片在各 snapshot 中数值相同，微调模型可能记住这些数字；
  如果在意这一点，可以用不同随机种子重新生成底座。

**数据集刻意设置的考点：** 日历效应（C51–C55 这类：环比大跌只是因为上周有预售）、辛普森悖论（mix_shift）、
小国家 / 小渠道的小样本噪声、问题中带有误导性的假设，以及变化在 ±5% 以内、应回答「无异常」的情况。

## 新增 case

在 `config/cases_train.yaml` 或 `config/cases_test.yaml` 末尾追加一条（`split` 与文件一致；case id 在两个文件之间不能重复）。注入算子（`scripts/synth.py`）：

| op | 效果 |
|---|---|
| `traffic_change` | 按比例缩放某切片的全部会话（包括购买会话及其订单）；转化率不变 |
| `nonpurchase_session_change` | 只缩放非购买会话 → 转化率变化，订单不变 |
| `conversion_change` | 一部分购买会话在结账时失败（删除订单，会话以 cancel 事件结束） |
| `return_rate_target` / `cancel_rate_target` | 把某切片的退货率 / 取消率推到目标值（整单状态变更） |
| `basket_size_change` | 多件订单缩减为单件（单价保持不变） |
| `price_change` | 将某切片的售价乘以系数 |
| `shipping_delay` | 将某切片的发货 / 送达 / 退货时间整体后移 |

切片过滤条件：`country / traffic_source / browser / category / department / distribution_center_id`。
运行 `py scripts/build_cases.py` 并确认 `gold/train/validation_report.md` 和 `gold/test/validation_report.md` 全部通过。

假设类型：`member_change`（某成员相对其均值变化 > 5%）、`series_change`（某序列变化 > 5%）、`member_is_driver`
（该成员是最大贡献者且解释 >= 50%）、`any_member_rate_change`（任一成员自身的比率变化 > 5%）。

## 已知局限

- 退货是整单退货（与 thelook 一致：订单与其商品共享同一状态），因此单个国家或品类的周退货率噪声较大；归因请使用贡献占比。
- 每个会话都有登录用户（原始 thelook 有匿名会话），以便按国家拆分流量和转化。
- Snapshot 是「成熟」的：所有发货 / 送达 / 退货结果都已观测到，因此 `returned_at` 等可能晚于 snapshot 日期。
- `users.traffic_source`（Search/Organic/Facebook/Email/Display）与会话来源 `events.traffic_source`
  （Adwords/Organic/Facebook/Email/YouTube）一一对应；Google = Search = Adwords。
- `reference/geo.csv` 清洗了少量脏值（如空城市名、被截断的波兰邮编）。

## 最终 holdout evaluation

系统冻结于 `7f30efe2fc2b7407f7869e04438a5dc1fd1c4cdd`。固定 SQL、单 agent、双 agent
在同一组 17 个 holdout cases 上各运行一次，共 51 次；[所有原始 traces 和失败记录](runs/final_holdout_20261130/README.md)均保留。

[当前报告](reports/final_evaluation/evaluation_report.md)将诊断内容与成功交付分开。
分项内容评分是在复盘初次结果后，对相同保存输出增加的补充分析，包含未通过交付检查的最终草稿；
[原始实现层验收结果](reports/final_evaluation_legacy_end_to_end/evaluation_report.md)保持不变。
Proposal 列出了分项评测指标，并未预先规定“九字段同时正确”的联合验收条件。
本次最终评测未运行额外的 LLM 叙述评分或 guardrail 实验。

只用已有输出检查或重新生成报告，不需要模型调用、API key、`.env`、DuckDB 或恢复快照：

```bash
python scripts/score_saved_outputs.py --check  # 验证保存的结果，不写文件
python scripts/score_saved_outputs.py          # 从保存的 runs 与 gold 重新生成报告
```

离线脚本仅需 Python 3.10+ 与 PyYAML（已有依赖版本为 `PyYAML==6.0.3`）。所有路径相对 repo 解析，可从其他目录调用脚本。
