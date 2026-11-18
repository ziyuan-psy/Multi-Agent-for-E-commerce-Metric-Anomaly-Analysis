# C06 本地数据接入验收

验收结果：**通过**。这是开发者使用 train gold 进行的数据验收，未运行或评测 LLM Agent。

- 仓库版本：`8e0c116dde43d624d743e6ba0578f10d25c2be88`
- 本地开发分支：`feature/single-agent-evaluation`
- 环境：Python 3.12.14；完整依赖版本见 [environment.txt](environment.txt)。
- 数据：已从仓库 packed 数据恢复 `data/base/` 和 `data/snapshots/snapshot_06/`。
- 查询库：仓库根目录 `snap06.duckdb`，包含七张表，验收时以只读模式连接。

## 完整性检查

仓库原有 `scripts/check_integrity.py` 已执行：底座和 C06 各 23 项检查全部通过，`violations: 0`，退出码为 0。
完整日志见 [integrity.log](integrity.log)。首次与数据库加载并行执行时出现内存不足，随后单独重跑通过；下面的复现命令应按顺序执行。

## SQL 对照 gold

`scripts/verify_c06.py` 执行了 `gold/train/cases/C06.yaml` 的全部五组 SQL，并逐行逐列比较结果：

| 查询 | 验收内容 | 结果 |
| --- | --- | --- |
| headline | 本周、上周、八周均值、变化率、异常标记 | PASS |
| headline_trend | W37–W45 九周趋势 | PASS |
| by_channel | 各渠道收入、变化率和贡献占比 | PASS |
| sessions_by_source | 各会话来源流量及贡献占比 | PASS |
| cvr_by_source | 各来源转化率、率效应和结构效应 | PASS |

所有保存的 SQL 结果单元格均匹配。数值比较使用绝对容差 `1e-6`、相对容差 `1e-10`，兼容 gold 中六位小数的舍入；此处并非未来 Agent 评分的 1% 业务容差。

关键结果：

| 指标 | 查询结果（展示舍入） |
| --- | ---: |
| 本周巴西收入 | 32,069.52 |
| 上周巴西收入 | 27,319.89 |
| 八周平均收入 | 27,004.90625 |
| 环比变化 | +17.3852% |
| 相对八周基线变化 | +18.7544% |
| 异常判定 | true |
| Facebook 对收入基线增量的贡献 | 99.7218% |

Facebook 会话数由上周 364 增至本周 612，转化率两周均为 25%。Search 收入环比 -0.7088%、相对基线 +0.9508%，不支持问题中的“Google 渠道下降导致收入上涨”假设。

逐项实际结果见 [sql_acceptance.md](sql_acceptance.md)；SQL、预期结果、实际结果、环境与 gold 哈希见 [sql_acceptance.json](sql_acceptance.json)。

## 复现

在仓库根目录使用已创建的虚拟环境，按顺序执行：

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/delta.py unpack snapshot_06
.\.venv\Scripts\python.exe -X utf8 scripts/check_integrity.py
.\.venv\Scripts\python.exe -X utf8 scripts/load_snapshot.py data/snapshots/snapshot_06 --to-duckdb snap06.duckdb
.\.venv\Scripts\python.exe -X utf8 scripts/verify_c06.py
```

如需在另一台机器创建相同依赖环境，可先创建 Python 3.12 虚拟环境，再运行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r reports/c06/environment.txt
```

验收未读取 test gold 或 test case 配置。`scripts/verify_c06.py` 和本目录使用、包含 train gold 信息，应留在开发者/评测端，不能提供给求解 Agent。恢复的数据、DuckDB 和虚拟环境由仓库现有 `.gitignore` 排除。
