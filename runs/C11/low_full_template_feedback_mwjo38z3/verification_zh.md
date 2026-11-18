# C11 完整模板反馈修正验收

实际原始状态为 completed，checks=[]；gold 为 8/9，acceptance_passed=false。尚未达到 completed + gold 9/9。

本次只修改缺少总体证据时的错误反馈：要求立即用 run_sql 执行已有完整 revenue_attribution_query_template，只替换原问题国家，保留所有 CTE 和 SELECT 列。反馈中的 evidence 会触发现有真实工具调用要求。没有修改 Agent、SQL 工具、评分器、模型参数或调用预算。

32 项离线测试通过。回放上次缺少总体字段的 trace，得到新的完整模板指令。本次实跑首次即执行完整模板，没有触发反馈修订，所以不能单凭这次结果证明新增反馈带来了改善或代表稳定性。

| 指标 | 本次实跑 |
| --- | ---: |
| 原始状态 | completed |
| Gold | 8/9 |
| 工具调用 | 3/15 |
| 模型请求 | 4 |
| 输入 tokens | 30,050 |
| 输出 tokens | 1,839 |
| 总 tokens | 31,889 |
| 耗时 | 22.26 秒 |
| SQL 错误 | 0 |
| HTTP 错误、超时 | 未观测到 |

low、600 秒总时限、单请求 120 秒、错误日志和其他设置保持不变。请求日志的 usage 加总与 result.json 一致，源码哈希与运行前 provenance.json 一致。

三个总体值来自 Q2，最终 JSON 与报告完全一致：
current=31,027.98；comparison=42,195.44；baseline=41,619.68625。
metric、异常判断、三个数值、根因类型、主因维度和值共八项均匹配 gold；主因为 Search，根因 channel_traffic_drop。

唯一失败字段是 hypothesis_check.verdict。原问题为“Why did US revenue drop sharply compared with last week?”，没有提出某个具体原因假设。模型自行将“Search 表现变差”写成用户假设并输出 supported；gold 对该字段的查找结果为 null。此处属于剩余假设处理问题，未在本次修改或调整评分以凑成 9/9。

原始 result.json、queries.json、events.json、requests.jsonl 和报告均保持不变。Gold 仅由运行后的离线评分器读取。核对详情见 gold_check.json，原始文件哈希和反馈回放见 verification.json。
