# 首次单 Agent 八案例串行批跑验收

按指定顺序 **C01、C06、C07、C11、C18、C21、C41、C46**，每例启动一个独立进程、执行一次。八例均已执行结束，**3 例原始状态为 completed，完整验收通过 2/8：C21、C46**。批次退出码为 1，表示存在未通过案例；脚本没有在首个失败案例处中断。

## 交付与执行方式

新增 `scripts/run_batch.py`，串行调用原有 `single_agent.py`；每个进程退出后，复用现有 `evaluate_case` 和 `evaluate_report` 函数。未修改 Agent、gold 评分器、报告检查器、DuckDB 工具、模型参数或错误日志实现。批跑层没有自动修复、重试、并发或补跑。Agent 原有的同一会话内最多两次检查反馈修订保持不变，其请求和成本全部计入各例统计。

每例在独立目录保存原有 console、requests、queries、events、result、report、gold 及报告检查记录，并新增 `batch_case.json` 记录进程退出码、原始状态、评分、用量及批跑阶段异常。汇总在每例结束后落盘；已有输出目录和重复 case 会被拒绝，防止覆盖记录或意外重复调用。无有效答复的 gold 为 N/A；未知用量不会记成已知的零用量。

完整验收要求：进程退出码 0、原始状态 completed、原评分器验收通过、独立报告检查通过。三个检查结果分别保存，互不替代。

## 本批实际结果

| Case | 原始状态 | Gold | 报告检查 | 工具 | 模型请求 | 输入 tokens | 输出 tokens | 总 tokens | Agent 耗时（秒） |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C01 | completed | 6/9 | passed | 4 | 5 | 57,238 | 853 | 58,091 | 12.90 |
| C06 | failed_checks | 6/9 | failed | 6 | 9 | 118,208 | 3,534 | 121,742 | 24.25 |
| C07 | failed_checks | 6/9 | failed | 5 | 8 | 97,989 | 3,098 | 101,087 | 21.78 |
| C11 | failed_checks | 6/9 | failed | 5 | 8 | 89,849 | 2,699 | 92,548 | 22.21 |
| C18 | failed_checks | 7/9 | passed | 6 | 9 | 120,327 | 3,560 | 123,887 | 26.10 |
| C21 | completed | 9/9 | passed | 5 | 7 | 81,509 | 2,502 | 84,011 | 19.86 |
| C41 | failed_checks | 9/9 | failed | 3 | 6 | 61,093 | 1,972 | 63,065 | 16.77 |
| C46 | completed | 9/9 | passed | 2 | 4 | 34,861 | 2,003 | 36,864 | 14.99 |
| 合计 | — | — | — | 36 | 56 | 661,074 | 20,221 | 681,295 | 158.86 |

批次墙钟耗时 **287.97 秒**，包含八个进程的导入、初始化和执行后评分；上表为 Agent 自身记录的运行时间，二者含义不同。没有未返回请求或未知用量案例。本次不估算货币价格。

## 未通过原因：仅记录，不自动修改

- **C01**：总体数值和异常标记正确，但选择 `mix_shift / country=China`，gold 为 `category_return_spike / category=Jeans`。原始状态 completed 和报告一致性 passed 并未保证原因选择正确，因此完整验收未通过。
- **C06**：选择 `funnel_conversion_drop / revenue_decomposition=orders`，gold 为渠道流量增长、Facebook。运行检查拒绝缺失匹配浏览器证据及报告中的排名措辞。
- **C07**：选择 `mix_shift / revenue_decomposition=orders`，gold 为渠道流量增长、Email。运行检查拒绝对收入使用 mix_shift，并拒绝报告中的排名措辞。
- **C11**：选择 `funnel_conversion_drop / revenue_decomposition=orders`，gold 为渠道流量下降、Search。运行检查拒绝缺失匹配浏览器证据及报告中的排名措辞。
- **C18**：原因类型 funnel_conversion_drop 正确，但主因选择 `revenue_decomposition=orders`，gold 为 `browser=Chrome`。运行检查因缺失匹配浏览器证据失败；现有独立报告检查 passed 的范围不包含这一运行证据要求。
- **C41**：九项结构化 gold 全部匹配，但原有受控措辞检查拒绝 conclusion 和 hypothesis explanation 中的渠道贡献/排名表述，最终状态保持 failed_checks，报告检查 failed。

以上为本次保存的预测与检查结果，未据此修改求解代码或再执行模型请求。前三个数值在八个案例中均匹配 gold；这不代表机制解释或整份报告都正确。报告检查属于定向一致性验收，不是任意文本的完整语义评分。本批也不构成多次运行稳定性估计。

## 设置与检查证据

课程模型保持 `@30875-fall26-openai/gpt-5-nano`，通过原 LiteLLM/Portkey 接口；所有请求均为 low、单请求 120 秒、无重试、max_completion_tokens=16384。原每例 600 秒总时限、15 次工具、18 次模型及请求间检查的 120,000 观测 token 预算保持不变。C06 和 C18 在最后一次返回后超过该观测 token 阈值；这是原预算检查发生于请求之间的行为，未放宽预算或追加请求。

执行前 **62 项离线测试通过**（24.024 秒，无模型调用），新增测试覆盖单例失败后继续、缺少结果的未知用量记录、评分异常后仍执行报告检查、禁止重复 case、禁止覆盖已有批次。八个数据库通过原只读配置预检查，预检查未调用模型或分析工具。

56 次请求均正常返回，保留 request ID、耗时和用量；逐例请求用量汇总与 result、batch_case、summary 一致。无 HTTP 错误、超时或取消。各例均只启动一次，运行前后源文件哈希不变，Agent/评分/报告/日志源码与提交 `1a7b036` 时相同。求解子进程不接收 gold；gold 只由各例执行结束后的现有评分器读取。

`manifest.json` 保存执行源文件哈希和案例顺序；`verification.json` 保存上述检查及原始产物哈希。完整父进程日志保存在相邻文件 `../serial_regression_20261117_01_console.log`。已扫描本批记录，未发现项目密钥。未提交或推送。
