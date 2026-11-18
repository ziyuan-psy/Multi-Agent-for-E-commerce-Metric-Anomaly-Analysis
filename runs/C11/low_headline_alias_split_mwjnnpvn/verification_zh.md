# C11 总量列名绑定修正验收

别名兼容已实现，31 项离线测试通过；本次仍未达到实际 completed、gold 9/9。原始运行和评分文件保持不变。

| 本次尝试 | 原始状态 | 工具调用 | 模型请求 | 输入 token | 输出 token | 总 token | 秒 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | failed_checks | 5 | 8 | 64,867 | 2,301 | 67,168 | 31.57 |
| 2 | failed_checks | 5 | 8 | 76,210 | 6,226 | 82,436 | 44.19 |

第一次仅修正同一查询内的别名兼容，模型却分三条标量 SQL 查询三个总体值；绑定器当时未支持分开返回。随后补上已有提示允许的独立标量结果绑定，并保留各值证据来源，再完整实跑一次。

第二次模型没有照抄渠道归因模板，遗漏总体列，逐周查询也没有给出 current_value/current_revenue、comparison_value/comparison_revenue 和 baseline_8p_mean；最后的 AVG 查询没有别名。因此 prediction 为 null，原始状态 failed_checks，gold 为 N/A，验收 false。

两次共报告 149,604 tokens；均无观测到的 HTTP 错误或超时。最新一次 44.19 秒，远低于 600 秒总时限。low、单请求 120 秒、总时限 600 秒、15 工具调用上限、错误日志、Agent 和 SQL 工具代码均保持不变。

兼容性回放检查：最初 C11 的 Q2 使用 current_revenue/comparison_revenue，现在能直接绑定为 31,027.98 / 42,195.44 / 41,619.68625；最终 JSON 和报告使用相同原始 SQL 数值。该检查只证明别名兼容，不当作新的 completed 或 gold 9/9。

重跑后还对独立标量绑定保留了原有 revenue 指标保护，离线测试通过；对本次 trace 回放仍拒绝缺少总体字段的结果，没有修改失败状态或伪造输出。

下一步的最小修正是让缺失总体证据的反馈明确要求执行已有完整 revenue_attribution_query_template，避免模型再次改写并遗漏总体列。本次未改提示或新增工具。

Gold 仅由运行后的评分脚本读取，未传入解题 Agent。原始文件哈希、两次运行统计和代码哈希见 verification.json。
