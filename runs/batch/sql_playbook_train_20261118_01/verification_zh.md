# 固定 SQL playbook：十二例 train 验收

在 feature/single-agent-evaluation 分支实现；基于 c39bd5a。本次提交一并归档 train/test 入口支持、最小固定 SQL playbook、离线测试和十二例 train 验收记录。

**12/12 完整通过：每例只执行一次，实际状态均 completed、gold 均 9/9、独立报告检查均通过。没有自动修复或重跑。**

| Case | 状态 | Gold | 报告 | 工具 | 模型请求 | 总 token | 求解秒 | 进程秒 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C01 | completed | 9/9 | passed | 4 | 0 | 0 | 0.32 | 2.80 |
| C06 | completed | 9/9 | passed | 6 | 0 | 0 | 0.57 | 2.91 |
| C07 | completed | 9/9 | passed | 6 | 0 | 0 | 0.58 | 3.36 |
| C11 | completed | 9/9 | passed | 6 | 0 | 0 | 0.58 | 3.28 |
| C18 | completed | 9/9 | passed | 6 | 0 | 0 | 0.56 | 3.01 |
| C21 | completed | 9/9 | passed | 6 | 0 | 0 | 0.63 | 3.35 |
| C26 | completed | 9/9 | passed | 7 | 0 | 0 | 0.68 | 3.21 |
| C31 | completed | 9/9 | passed | 4 | 0 | 0 | 0.38 | 3.02 |
| C36 | completed | 9/9 | passed | 4 | 0 | 0 | 0.35 | 2.64 |
| C41 | completed | 9/9 | passed | 4 | 0 | 0 | 0.51 | 3.01 |
| C46 | completed | 9/9 | passed | 6 | 0 | 0 | 0.54 | 2.92 |
| C51 | completed | 9/9 | passed | 3 | 0 | 0 | 0.26 | 2.97 |

工具合计 62 次，其中 SQL 50 次，schema 12 次。每例 3–7 次，均在统一 15 次上限内。模型请求、输入/输出 token 和模型费用均为 0。求解累计 5.96 秒；整批 39.07 秒，包含启动与评分。

复用 main 的 series_sql 通用查询生成器，未调用 build_case/main 或隐藏配置；现有 QueryTools 负责所有查询与调用预算，main 生成器、现有工具和评分规则均未修改。reporting.py 仅增加 playbook 专用报告标题，默认单 Agent 报告保持原样。批跑新增 method 选择，默认仍是 single_agent。

每个求解子进程均开启独立访问拦截与审计：禁止读取 gold（公开 train 问题除外）、隐藏 case 定义和 .env，禁止网络连接、LiteLLM 和 ADK 模型导入。十二例的 solver_access_audit.json 全部为零。评分只在求解进程退出后由父进程读取 train gold；父进程同样禁止 test 目录读取。没有 test gold 读取或正式 test 运行。

118 项离线测试全部通过；覆盖规则对合成数值的响应、无凭据/无 gold 的完整求解、共享调用预算、批跑接线、原有 Agent 与报告/评分回归。离线测试中的 test 路由仅使用合成 fixture。

已核对源码和十二个 DuckDB 在批跑前后哈希一致；没有 SQL 错误或截断。preflight 保存求解拦截脚本、代码和数据库哈希，verification.json 保存校验结论与原始记录哈希。

当前只验收这十二个 train，不代表全部 38 个 train 或 17 个 test 的覆盖与成绩。此版本对非收入的 department 范围、异常订单数的归因、AOV/送达时长等其他指标的异常机制及未覆盖的假设会保存证据后停止。具体固定规则和边界见 SQL_PLAYBOOK.md；本次没有根据 gold 失败调参。
