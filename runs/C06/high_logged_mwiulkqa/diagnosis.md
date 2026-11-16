# C06 high 请求诊断

保持课程模型、high 和所有原有限制；仅增加日志。本次只运行一次。源码去除两行日志接入后，SHA256 与修改前完全一致。

## 结果

总耗时 300.07 秒，状态 stopped，触发外层 300 秒总时限。没有复现 HTTP 500，也没有单次请求达到 120 秒超时。

| 请求 | 耗时（秒） | 结果 / finish_reason | 输出 token | reasoning token |
| --- | ---: | --- | ---: | ---: |
| 1 | 63.332 | tool_calls | 12054 | 12032 |
| 2 | 76.570 | tool_calls | 14029 | 13696 |
| 3 | 38.309 | tool_calls | 7821 | 7040 |
| 4 | 46.238 | stop | 8463 | 8064 |
| 5 | 40.363 | tool_calls | 6193 | 5888 |
| 6 | 33.717 | cancelled | 未返回 | 未返回 |

六次模型请求累计 298.529 秒，占总时长约 99.5%。第六次仅等待 33.717 秒便被外层取消，日志记录 CancelledError；没有收到 HTTP 响应，因此该次没有可记录的服务端 request ID、错误响应或 token 用量。

前五次返回报告了 31,405 输入、48,560 输出，共 79,965 token；输出中 46,720（约 96.2%）是 reasoning token。完整计费量未知，因为第六次尚未返回用量。

时间主要耗在模型/API 请求上，而非 DuckDB。大量 reasoning 与 high 的耗时表现相符；客户端日志无法进一步区分服务端排队、推理和网络耗时。所有成功请求均正常结束（tool_calls / stop），没有 length，因此本次不能证实上次空响应是输出额度耗尽。

## HTTP 500 的定位边界

前五次均已记录 Portkey trace ID 和上游 x-request-id（见 requests.jsonl）。本次未发生 HTTP 500，无法据此判断此前错误来自 Portkey 还是上游；此前日志缺失的 request ID 和原始响应无法事后补回。错误分支已通过离线模拟 500 验证，实际出错时保留异常链中的 HTTP 状态、原始响应体和标识头，并脱敏项目 API key。

## C06 草稿与 gold

第 4 次请求返回草稿，结构化 9 项字段均匹配 gold：当前 32069.52、上周 27319.89、8 周均值 27004.90625，根因为 channel_traffic_spike，主因 Facebook，拒绝 Google 下降假设。

当时尚未查询 sessions，现有检查正确要求补查。第 5 次请求执行的 Q4 显示 Facebook sessions 364 → 612、purchase_sessions 91 → 153，转化率均为 25%。保存的草稿加完整 SQL 记录可通过离线程序检查，但第 6 次修订未返回，不能把本次记作完整成功。

草稿仍把 Search 相比 8 周基线的 +116.23 混成了与上周的比较：Search 实际环比约 -0.7%，相比基线约 +1.0%。因此 9/9 仅指结构化字段，报告表述仍有问题。未修改提示词或验收逻辑。

| 指标 | 历史 low | 本次 high |
| --- | ---: | ---: |
| 耗时（秒） | 67.99 | 300.07 |
| 工具调用 | 8 | 4 |
| 模型请求 | 11 | 6（5 返回，1 取消） |
| 已报告 token 总数 | 101,557 | 79,965，另有未返回用量 |
| 结果 | 经离线重验通过的完整旧答案 | 草稿 9/9，修订超时 |

历史 low 的运行早于别名校验修正，费用包含旧校验的额外修订；这不是同版本受控 A/B，也不是稳定性结论。Gold 仅在本次求解结束后由开发者离线读取。

## 文件与校验

- requests.jsonl：逐请求日志（成功响应 ID、耗时、finish_reason、usage；错误原始响应及取消记录）。
- result.json / queries.json / events.json：原始运行记录，保持不变。
- gold_check.json：仅对保存草稿的离线核对。
- provenance.json：源码哈希、原有限制及日志接入校验。
- 8 项离线测试通过，无额外模型调用。

参数维持 high、每次输出上限 16384、请求 timeout=120、num_retries=0、总时限 300 秒、15 次工具调用、18 次模型请求和 120000 已观察 token 预算。

参考：[OpenAI Chat Completions 参数说明](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create)：max_completion_tokens 同时包含可见输出与 reasoning token；本次没有发生 length 截断。
