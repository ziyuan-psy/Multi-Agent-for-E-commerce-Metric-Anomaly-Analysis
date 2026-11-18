# C06：历史 low 与 600 秒 high 对比

总时限已由 300 秒改成 600 秒。运行代码只有这一处变化，逆向替换后的 SHA256 与上次代码完全一致。课程模型、high、单次 120 秒超时、16384 输出 token、零自动重试、15 次工具、18 次模型请求、120000 已观察 token 预算、提示词与 DuckDB 工具均保持原样。

本次仅发起一次 C06 运行。第二次请求返回 HTTP 500，于 155.87 秒停止，没有触及 600 秒总时限。因此这次不能验证延长总时限后能否完整跑通。

| 指标 | 历史 low | 本次 high（600 秒上限） |
| --- | --- | --- |
| 结果 | 旧答案经别名修正后离线重验通过 | HTTP 500，未生成答案 |
| Gold 结构化字段 | 9/9 | N/A：没有答案 |
| 工具调用 | 8/15 | 1/15，仅 get_schema |
| SQL 成功 / 错误 | 5 / 2 | 0 / 0 |
| 模型请求 | 11 | 2（一次成功，一次 HTTP 500） |
| 已报告输入 token | 92,089 | 4,104 |
| 已报告输出 token | 9,468 | 13,461 |
| 已报告总 token | 101,557 | 17,565 |
| 耗时 | 67.99 秒 | 155.87 秒 |

High 的 token 用量仅覆盖第一次成功响应；返回 500 的请求未提供用量，不能将缺失用量视为零，也不能据此推断 high 更省额度。

历史 low 运行早于别名校验修正，耗时和用量包含旧校验带来的额外修订。这不是同版本受控 A/B，也不是稳定性结论。

## 逐请求记录

| 请求 | 耗时 | 结果 |
| --- | ---: | --- |
| 1 | 98.950 秒 | tool_calls → get_schema；返回 17565 token，其中 reasoning 13440 |
| 2 | 55.453 秒 | HTTP 500，无答案、无用量 |

原始错误响应：

~~~json
{
  "status": "failure",
  "message": "Internal Server Error",
  "request_id": "220b2b51-3b38-45cd-a526-e3804464e7db"
}
~~~

错误响应中的 request_id：220b2b51-3b38-45cd-a526-e3804464e7db。
响应头 cf-ray：a5b45f1df9faa014-DFW。

该失败响应没有返回 Portkey trace ID 或上游 x-request-id；上面的 UUID 来自错误响应体，不能把它直接当作上游 OpenAI 的 request ID。第一次成功请求的 Portkey trace ID 和 x-request-id 保存在 requests.jsonl。

500 响应仅给出通用 Internal Server Error，尚不能区分课程网关/Portkey 与上游的根本故障。可以确认：这次停止由 HTTP 500 引起，发生时既没有达到 120 秒单次超时，也没有达到 600 秒总时限；尚未执行 SQL。

## Gold 验收范围

本次 prediction=null、queries.json 只有 get_schema，没有可与 gold 比较的答案或 SQL 结果。因此准确率为 N/A，不能记作 0/9，更不能记作通过。历史 low 的 9 项结构化 gold 字段由现有比较脚本重新核对，全部匹配；这不包含完整文本质量评分。Gold 只在运行结束后由离线比较脚本读取。

## 文件与验证

- requests.jsonl：原始逐请求日志，包含本次真实 500 的响应体及异常链。
- result.json / queries.json / events.json：未修改的运行输出。
- comparison.json / comparison.md：现有脚本生成的离线比较；无答案的 gold 分数显示 N/A。
- gold_check.json：本次核对结果，gold_fields_passed 为 null。
- provenance.json：源码哈希及只修改总时限的校验。
- 8 项既有离线测试通过；无额外模型重试。
