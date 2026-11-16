# Minimal single-agent baseline

One ADK Investigator uses `get_schema()`, `run_sql()` and `get_sessions()` to investigate a train
case. There is no second agent, MCP server, web UI or persistent conversation memory.

The code adapts the instructor's
`Week7_Planning_Reflection_and_Verification_GoogleADK.ipynb`: cell 3's imports and
LiteLLM/Portkey configuration, cell 7's Runner/session/event loop, and cell 9's
basic ReAct Agent with ordinary Python tools. The unused MCP-handler switch is
also used in the Week 12 example. Domain instructions and DuckDB tools are new.

## Run C06

From the repository root, after the existing C06 data acceptance:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-agent.txt
.\.venv\Scripts\python.exe -X utf8 single_agent.py --case C06
```

The project `.env` supplies `OPENAI_API_KEY` and optionally `OPENAI_MODEL`.
The default is the instructor's `@30875-fall26-openai/gpt-5-nano` through
`https://api.portkey.ai/v1`. Project settings deliberately take precedence over
unrelated inherited API credentials. Never commit `.env`.
The project sets `reasoning_effort="low"` and at most 16,384 output tokens
per request. Parallel tool calls are disabled so each SQL error/result feeds the
next decision; no other models or review agents are used.

`get_schema()` includes calendar-derived half-open SQL date ranges and a complete
session query template built from the metric dictionary's session grain. The
instructions use these ranges and require CTEs to be defined in the same query;
unknown table/CTE errors name the missing reference so the Agent can repair it.
The revenue attribution template returns per-channel current revenue, eight-week
mean, increments, contribution shares and headline totals. The checker ranks the
observed increments, reconciles channel totals, and requires current/comparison
session evidence labelled with the selected channel's mapped session source.
Session evidence now uses `get_sessions(country)`: code executes the verified
template with bound parameters. Handwritten event SQL is rejected by `run_sql`;
all tools still share the same 15-call budget, and a session query counts once.
Every revision restates the original question and keeps the target metric and
overall population fixed. Code binds headline values to overall query totals;
session/conversion queries supply mechanism evidence only.

`reporting.py` binds the three headline numbers to overall query totals and builds
the report's typed numeric facts with units and evidence IDs. The model supplies
categorical decisions and qualitative prose without numeric claims. `result.json`
keeps both the raw `model_prediction` and code-bound `prediction`; `report.md`
uses code-generated numbers, and `report_facts.json` keeps their raw values.
The numeric part of gold evaluation now measures system output rather than
model-generated arithmetic. The dictionary specifies money but no currency code.

Each invocation creates `runs/C06/<run-id>/` containing `report.md`, `result.json`,
`queries.json` (SQL and actual results), and `events.json` (visible messages and
code feedback). Model calls consume course API credits. No prices are assumed;
observed token counts and elapsed time are recorded for later cost calculation.

`requests.jsonl` records each model request's start/end, elapsed time, returned
request IDs, finish reason and usage (including reasoning tokens when supplied).
Errors retain the raw HTTP response body, with the project API key redacted.
Cancellation without an HTTP response is recorded explicitly. Request headers,
prompts and hidden reasoning text are not logged. This wrapper adds no retries
and does not change model settings or time limits.

## Limits and checks

- At most 15 tool executions in total, including schema, rejected SQL and SQL
  errors. The count is checked before each execution. A further request stops
  the run with partial evidence; all attempts at revision share this budget.
- One SELECT/CTE per query, no external files/network/table functions, no private
  fields, 100 returned rows, and a 15-second query interrupt.
- Source DuckDB opened read-only; temporary views remove personal columns.
- At most 18 model requests, 600 seconds, and a best-effort 120,000 observed-token
  budget. Token limits are checked between requests, not a hard monetary cap.
- The model interface enforces the final JSON structure. Python checks that the
  headline numbers have actual query support and the anomaly flag follows the
  eight-week rule. Traffic causes need session/conversion query results with
  consistent arithmetic. Up to two corrections by the same Agent are allowed;
  missing evidence requests a real tool action. These checks do not prove every
  causal claim or SQL definition correct.

The model sees only the question, safe schema/query results, metric dictionary,
and business calendar. It does not see case/snapshot IDs, gold or injection labels.
Any developer comparison with gold must happen after the run, outside this module.

## Offline checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

These tests use a small temporary database and make no model calls.

## C06 verification

The latest code-session/report run genuinely returned original status
`completed`, `checks=[]` and gold 9/9 in one full run. It used 7 model requests,
5 tools, 67,848 reported tokens and 37.50 seconds, with no HTTP 500 or timeout.
The fixed session query succeeded; all 26 displayed numeric facts were checked
against the original query columns and units. Search revenue and Adwords sessions
are labelled separately, without the earlier unit error. See the
[final report](runs/C06/low_code_session_report_mwjk1q6w/report.md) and
[verification](runs/C06/low_code_session_report_mwjk1q6w/verification_zh.md).

The earlier scope-fix run genuinely returned original status `completed`, with
`checks=[]` and 9/9 structured gold fields. It used 5 model requests, 3 tools,
42,931 reported tokens and 32.31 seconds, without HTTP 500 or timeout. Revenue
and all three Brazil-wide totals stayed unchanged after session evidence was
added. Facebook sessions were 364 to 612, with conversion 25% in both weeks.

The first run of the same scope-fix code failed on invalid session SQL; the
unchanged second run passed. Both originals and the combined 142,879 reported
tokens are retained in the [full fresh-run verification](runs/C06/low_scope_fix_retry_mwjjdvys/verification_zh.md).
This is a successful single-case execution, not a stability estimate. The final
prose still labels Google session counts as revenue; 9/9 scores structured fields,
not full narrative correctness.

Before the scope fix, a fresh confirmation run used the corrected code and failed:
its original status is `failed_checks`, with 6/9 final gold fields. It took 46.41
seconds, 7 model requests, 4 tools and 61,054 reported tokens, with no HTTP 500 or
timeout. During revisions the model substituted Facebook-only revenue for Brazil
total revenue; the reconciliation check correctly rejected the scope mismatch.
This did not confirm `completed` plus gold 9/9. See the
[fresh run verification](runs/C06/low_completed_confirm_mwjier07/verification_zh.md).

The earlier `low` answer and saved query results passed offline revalidation and
matched all nine structured gold fields. The model selected Facebook by revenue
increment and queried its sessions (364 to 612), purchases (91 to 153) and
conversion (25% in both weeks). This run used 9 model requests, 6 tools, 83,655
reported tokens and 69.61 seconds, with no HTTP 500 or timeout.

Its original status remains `failed_checks`: the checker wrongly required a
previous-week column in every baseline attribution result, ignoring valid Q5
evidence. The corrected checker accepts Q5 and Q6 with the unchanged final answer;
no extra model request was made for revalidation. The first development attempt
hit the unchanged observed-token budget before obtaining session evidence. Both
runs and their usage are retained in the [validated report](runs/C06/low_attribution_fix_retry_mwjhzfa9/validated_report.md).

The preceding date/session fix run completed with a wrong Search driver (8/9);
its [original verification](runs/C06/low_date_session_fix_mwjh0y45/verification_zh.md)
is retained.
The preceding `low` run failed on the baseline boundary and missing session
evidence; its [original verification](runs/C06/low_600s_mwiw0zkg/verification_zh.md)
is retained.
The preceding `high` run with a 600-second total deadline stopped on HTTP 500
after 155.87 seconds, before any answer or SQL. See the
[comparison](runs/C06/high_600s_mwivcpru/comparison_zh.md).
The earlier 300-second diagnostic run timed out during revision; its provisional
draft matched nine structured gold fields. See its
[request diagnosis](runs/C06/high_logged_mwiulkqa/diagnosis.md).

The historical run in `runs/C06/eebd1b25/` used 8/15 tools, 11 model requests and 67.99
seconds. Its unchanged model prediction matches all nine checked gold fields
(three numeric fields use the dataset's tolerance). Gold was read only afterwards
by the developer comparison, not by the solving Agent.

The original runtime status was `failed_checks` because the checker did not
recognize SQL's `purchases` alias for `purchase_sessions`. After this validator
fix, the saved prediction and query results passed offline revalidation without
more model calls. Original files remain intact; see
[validated_report.md](runs/C06/eebd1b25/validated_report.md) and
[validation.json](runs/C06/eebd1b25/validation.json).

Only C06 has been verified. This is not a full narrative score or a stability
claim: the report's wording that Google did not drop is too strong (its revenue
was down about 0.7% WoW, while up about 1.0% versus baseline). Retain this issue
for later report-quality evaluation. Other `runs/` folders are development
attempts and should not be counted as a final benchmark.
