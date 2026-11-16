# C46 首次覆盖运行验收

实际原始状态为 failed_checks，gold 为 6/9，acceptance_passed=false。Agent、工具、评分器、配置与 C11 已验收版本一致，未修改代码或设置，也未重写原始结果。

| 指标 | 本次完整运行 |
| --- | ---: |
| 原始状态 | failed_checks |
| Gold | 6/9 |
| 工具调用 | 6/15 |
| 模型请求 | 9 |
| 输入 tokens | 98,347 |
| 输出 tokens | 5,034 |
| 总 tokens | 103,381 |
| Agent 耗时 | 46.18 秒 |
| SQL 成功 / 错误 | 5 / 0 |
| HTTP 错误、超时 | 未观测到 |

low、600 秒总时限、单请求 120 秒、错误日志及其余设置保持不变。运行前后源码哈希相同，当前代码 commit 为 8aef6aa。源码未改动，本次未重复运行离线测试；该版本此前 34 项测试通过。

三个总体值与 gold 匹配：current=41,206.31；comparison=42,195.44；baseline=41,619.68625。相对八周基线为 -0.99%，环比为 -2.34%，未达到相对基线绝对变化超过百分之五的异常门槛。

Agent 正确输出 anomaly_exists=false，metric、三个总体值和假设 verdict 也匹配 gold。但它仍输出 root_cause_type=mix_shift，main_driver=traffic_source/Search；gold 要求 no_anomaly、main_driver=null。因此根因类型和主因的两个字段失败，共 6/9。

原校验器指出 mix_shift 只适用于比例指标的权重变化。既有两次同 Agent 反馈修订均未纠正，反而重复查询 session。六次工具调用和全部九次模型请求均包含在上述统计内；没有在此次任务中继续修改 Agent 或额外付费重跑。

首次进程在 QueryTools 初始化的 SHOW TABLES 阶段遇到 DuckDB 内存分配错误，尚未开始模型请求、分析工具调用或 Agent 计时，未产生 result.json/requests.jsonl；记录在 runs/C46/coverage_mwjpxme3。随后按原配置的启动检查成功，再进行本次完整运行。该启动故障原因未确定，不能根据之后可用内存推断最初原因。首次启动没有 API token 用量，准备与启动时间不包含在 46.18 秒 Agent 耗时内。

原始 result.json、queries.json、events.json、requests.jsonl 及报告均保持不变。gold_check.json 记录逐项结果，verification.json 记录日志统计、源码核对、启动故障和原始文件哈希。Gold 仅由运行后的评分器读取。

该案例暴露的下一处最小改进方向是无异常分支：无异常时不要强行给出异常根因或主因，同时继续回答用户提出的具体假设。本次只记录问题，尚未实施该修正。
