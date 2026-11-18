# Minimal single-agent baseline

One ADK Investigator uses `get_schema()`, `run_sql()`, `get_revenue()`,
`get_revenue_decomposition()` and `get_sessions()` to investigate a train
case. There is no second agent, MCP server, web UI or persistent conversation memory.

Return-rate questions use a smaller tool set: schema, `get_return_rates(dimension)`
and read-only SQL. The model has no revenue/session tools on this path. Metric
words and dictionary country names in the original question define a fixed target;
no named country means all countries. The native schema fixes the metric, and the
return-rate tool's wrapper binds that population without exposing a country argument.
Its overall/category/country views use Returned divided by non-Cancelled items,
average the eight prior weekly rates, and provide canonical headlines and category
rate/mix effects. Headline binding is metric-aware. Independent report acceptance
checks the original metric and both headline and breakdown scopes, as well as
the typed rate/count facts. This is dictionary-phrase matching, not a general
natural-language parser.

A country return-rate driver now needs its own observed country member and
rate/mix checks. It cannot bypass a stronger, concentrated category rate increase.
The same check runs during investigation and independent report acceptance;
it uses query effects and does not hardcode a case, country or category.

Conversion-rate questions likewise use schema, `get_conversion_rates(dimension)`
and read-only SQL, with the original population bound in code. Overall and
`session_source` views count deduplicated sessions and purchase sessions, then
return conversion rates, traffic weights and own-rate/mix effects. They reuse
the return-rate aggregation logic and eight-week calendar. Checks distinguish
member-rate deterioration from denominator-weight changes, reconcile channel
counts with overall counts, and test a channel-conversion hypothesis separately
from the overall anomaly. Code fills percentages, session counts and percentage
point effects in the report, including any weekly-mean decomposition residual.
Session traffic weight means source sessions divided by all sessions;
`purchase_session_share` means source purchase sessions divided by all purchase
sessions. Code computes and labels both separately. Model prose may describe
an explicitly named source's session traffic share when the direction matches
its queried baseline/comparison weight. Ambiguous denominators, converted-session
shares substituted for traffic weights, and contradictory directions are rejected.
Numbers and contribution/ranking statements remain code-generated. These are
targeted English phrase checks, not unrestricted semantic judging.
Conversion report prose uses literal source names directly, without role/rank
adjectives. The model-facing tool view labels the selected source `driver_candidate`;
the original `dominant_member` query/trace metadata remains intact for code checks.
If ranking prose appears, feedback names the concrete source to use. Rank and
contribution statements remain code-generated, with the existing guard retained.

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
`get_sessions(country, dimension="browser")` uses the same session grain and
limits to return weekly browser sessions, purchase sessions and conversion rates.
Only `session_source` (default) and `browser` are accepted as dimensions. Browser
conversion causes require matching current/comparison and eight-week baseline
evidence; a channel traffic claim with eight-week evidence must show the claimed
session change. A stable traffic count alone cannot explain declining conversion.
The tool also returns a code-computed `period_summary` for each member, separating
current/comparison/eight-week mean sessions and conversion rates and their changes.
It adds no query or tool call. Traffic-loss investigations compare both channel
and browser views; a revenue channel's contribution does not establish a cause.
If a draft fails checks after browser data is available, the existing same-Agent
feedback quotes the observed session/conversion comparisons and does not force
another query. The model still chooses the categorical answer; the code does not
replace its cause, member or hypothesis verdict. The two-revision cap is unchanged.

Revenue investigations now require `get_revenue(country)`, which executes the
existing complete attribution template in code. Its overall and channel
baselines use the same eight complete weeks before the current week, dividing by
eight even if a member has a zero week. The code-owned result takes precedence
over handwritten headline/channel queries. This tool uses a bound country and
counts once toward the unchanged 15-call budget. It prevents rewritten revenue
SQL from substituting a nine-week mean or an eight-week sum in live output.
Its `headline_check` shows the existing anomaly formula applied to those totals.
Rejecting a traffic-loss hypothesis does not make anomalous revenue normal;
feedback keeps that target-metric decision separate from the mechanism. The raw
model flag and cause remain preserved and checked, rather than overwritten.
Explicit English traffic-loss hypotheses are checked against saved overall
session volume, separately from conversion changes. The native JSON schema now
restricts driver dimensions to dictionary keys and uncertainty to two bounded,
factual statements. Generic funnel-mechanism verbs are allowed; channel
contribution/ranking and calendar statements remain code-controlled.

Revenue investigations may use `get_revenue_decomposition(country)` as optional
supporting evidence for basket-size or price mechanisms. It does not replace a
channel/browser driver supported by sessions, and an orders change alone does
not identify its underlying mechanism. Missing browser evidence still requests
`get_sessions(country, dimension="browser")` even when decomposition is available.
One read-only query returns nine weekly rows of non-cancelled orders, units and
revenue, plus units per order, average unit price and AOV. The tool computes
current/comparison/eight-week means and the three revenue-identity factor changes.
Baseline identity references use ratios of eight-week totals so the product
reconciles exactly; the report's baseline facts retain arithmetic weekly means.
The derived `revenue_decomposition` dimension accepts the observed component key
(`orders`, `units_per_order`, `avg_unit_price`). The model still selects the cause
and member; code checks the choice and fills the numeric report facts.

For a clear single general-why question without explicit causal language, the
native schema requires empty hypothesis/evidence and `not_applicable`. A factual
premise such as stable order counts is not a proposed cause. Questions that
explicitly ask about a candidate cause retain supported/rejected evaluation.
This is a targeted English question-shape rule, not a general semantic parser.
Every revision restates the original question and keeps the target metric and
overall population fixed. Code binds headline values to overall query totals;
session/conversion queries supply mechanism evidence only.

For a non-anomalous metric, the Agent returns `no_anomaly` and `main_driver=null`;
the existing calendar-specific no-anomaly type remains available for documented
calendar explanations. A named-channel concern in the original question remains
an explicit hypothesis even in this branch: it must be tested against the member's
own baseline, not erased or rejected solely because another member contributes more.
The validator rejects forced anomaly attribution without forcing an unnecessary
SQL/session action just to correct categorical fields.

`reporting.py` binds the three headline numbers to overall query totals and builds
the report's typed numeric facts with units and evidence IDs. The model supplies
categorical decisions and qualitative prose without numeric claims. `result.json`
keeps both the raw `model_prediction` and code-bound `prediction`; `report.md`
uses code-generated numbers, and `report_facts.json` keeps their raw values.
Channel and browser session facts retain separate labels, units and evidence IDs.
The numeric part of gold evaluation now measures system output rather than
model-generated arithmetic. The dictionary specifies money but no currency code.

Calendar statements are code-generated only after matching documented events to
the overall SQL's country filter and the fixed analysis periods. A match alone
does not establish causation. Revenue contribution text is also code-generated,
using channel increments versus the eight-week mean and reconciling channel
totals to the headline. If the required channel columns are absent, the existing
same-Agent feedback requests the complete revenue SQL template. Model prose
must omit calendar and channel ranking/contribution claims, including negations;
hypothesis explanations compare the named member with its own baseline.

`report_check.json` records separate report consistency checks. The checker also
compares the published Markdown with the checked facts, context and prose; it
uses no gold, extra model or second Agent. This is targeted consistency checking,
not an unrestricted semantic judge of every possible explanation.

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

Feedback now lists absent validated query results explicitly, using the metric,
selected mechanism and saved tool views. Error text is not used to decide whether
to query. If required results are present, the next revision uses tool mode
`NONE` and edits only JSON/text; missing results use `ANY` within the original
tool budget. `events.json` records `required_queries` and `revision_tool_mode`.
This adds no Agent, retry or model stage and keeps the existing two-revision cap.

For conversion-rate reports, `report_view` now generates the source fact sentences
from the selected, queried session source. It changes only the displayed conclusion
and hypothesis evidence. Metric, anomaly, root cause, driver, verdict and headline
values remain unchanged and are still checked against query evidence. Raw model
text stays in `model_prediction`, `prediction`, `final_text` and `events.json`;
`report_prose` records what is displayed and `model_prose_checks` keeps raw wording
warnings for audit. Report acceptance checks the generated Markdown and facts,
instead of rejecting a valid report for model prose that is not published.
The selected return-rate member and revenue browser conclusions now use the same
presentation-only mechanism. Their queried own-baseline facts replace raw calendar
or ranking prose; the original model text, decisions and wording warnings remain
available for audit. Missing query results never generate a replacement fact.

Revenue channel report conclusions now use the selected `traffic_source` member's
queried revenue and session facts. For the supported named-channel hypothesis
patterns, displayed evidence uses the hypothesis channel's own queried revenue,
sessions and conversion, independently of the overall driver. Only the report
copy's conclusion/evidence change; the original model text, hypothesis, verdict
and other structured decisions remain intact. Wrong decisions and missing queries
still fail the existing checks; this adds no model call or query.

Named-channel hypothesis facts are now generated independently of the main driver,
including `no_anomaly` with `main_driver=null`. Channel resolution reuses the
dictionary aliases (`google` -> `Search` / `Adwords`) and recognizes decline
questions as well as growth/problem questions. Explicit traffic declines use
session volume; a channel revenue-decline question uses that channel's revenue.
The same own-baseline threshold checks still validate the model's verdict.

When the original revenue question explicitly says orders stayed stable, missing
query routing requires the existing revenue decomposition tool even if the draft
selected a channel dimension. Runtime and report checks both require that evidence.
Feedback then points to the observed orders/units-per-order/unit-price factors;
code does not assign the mechanism or override an evidenced channel/browser cause.
These remain targeted English question patterns, without case-ID rules.

Revenue channel drivers use `traffic_source` with the revenue label (`Search`),
while `session_source=Adwords` is supporting session evidence. The revenue output
schema excludes `session_source`, retains browser/component dimensions, and fixes
an explicit hypothesis to the original final question. Feedback identifies the
channel revenue-delta candidate separately from the user's hypothesis; it does
not override a supported browser or basket mechanism.

Feedback now states the selected revenue channel's current sessions, its
eight-week baseline and relative direction, with the corresponding
`channel_traffic_spike` or `channel_traffic_drop` label when the change exceeds
the dictionary threshold. This replaces the generic browser suggestion when the
claimed channel direction is opposite, and is also supplied during revisions of
other invalid cause labels. Near-baseline or missing session evidence does not
force a traffic label. The model must return its corrected JSON; code never
assigns the cause label or changes the selected driver.

Named-channel traffic-growth/problem questions are checked against that channel's
own queried sessions, conversion and revenue relative to the eight-week baseline.
A small decline within the dictionary threshold does not establish a channel
problem. These are targeted English question patterns, not general semantic
judging or proof of an operational cause. A traffic-loss question requests both
channel and browser session views even if the current draft has not yet chosen
a browser cause. Only genuinely absent query views permit another tool action;
the existing two-revision cap and all model/runtime settings remain unchanged.

## Serial batch and scoring

From the repository root, with the selected snapshot DuckDB files already loaded:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/run_batch.py --cases C01 C06 C07 C11 C18 C21 C41 C46
```

The thin runner starts one isolated `single_agent.py` process per case, serially,
then calls the existing `evaluate_case` and independent `evaluate_report`
functions. It never changes Agent settings, repairs an answer or reruns a case.
The existing Agent's same-session feedback remains unchanged. The 600-second
deadline applies to each case; batch wall time includes all cases and scoring.
Duplicate/unknown train IDs and an existing output folder are rejected.
Use `--output runs/batch/<new-name>` to choose a fresh batch directory.

Each case has its own console, request, query, result, gold and report records;
`batch_case.json` records process exit, original status, scores, usage and any
batch-stage exception. A failed process or scoring/report exception does not
prevent the next case. No answer or missing artifact is recorded as unavailable,
with the original logs retained. Token totals include only recorded usage;
failed/in-flight requests may have additional unknown usage.

`manifest.json` records source hashes and the case order. `summary.json` and
`summary.md` are saved after each case and show original runtime status, gold,
report acceptance, tool/model calls, input/output/total tokens and elapsed time.
Full acceptance requires exit zero, original `completed`, existing gold
acceptance and separate report acceptance. A nonzero batch exit means at least
one case did not pass; it does not mean the batch stopped at that case.

The first same-version eight-case batch finished all eight invocations, with
three original `completed` statuses and **two full passes: C21 and C46**.
C01 completed with gold 6/9; C06/C07/C11 failed checks with 6/9; C18 failed
checks with 7/9; C41 matched gold 9/9 but failed report wording checks.
The batch retained every result without Agent changes or reruns. It used 36
tools, 56 model requests and 681,295 tokens (661,074 input; 20,221 output).
Summed Agent time was 158.86 seconds; batch wall time including startup/scoring
was 287.97 seconds. All requests returned with usage/IDs; no HTTP error or
timeout occurred. All 62 offline tests passed before execution. See the
[batch summary](runs/batch/serial_regression_20261117_01/summary.md) and
[verification](runs/batch/serial_regression_20261117_01/verification_zh.md).
These results show the current run's gaps; historical isolated successes do
not substitute for this batch's original statuses and independent acceptance.

After making revenue decomposition optional supporting evidence and preserving
missing-browser tool requests, one new serial run each of C06/C07/C11/C18
returned original `completed`, gold **9/9** and passed separate report acceptance
in all four cases. Channel drivers stayed Facebook/Email/Search; C18 queried
the browser view and selected Chrome. No decomposition call was needed in these
four executions. The runner, scorers, logging and model/budget settings were
unchanged; no case was rerun within the batch. All 64 offline tests passed.
The batch used 14 tools, 23 model requests and 251,702 tokens (243,184 input;
8,518 output), with 72.83 seconds summed Agent time and 136.59 seconds batch
wall time. No HTTP error or timeout occurred. See
[summary](runs/batch/auxiliary_decomposition_20261117_01/summary.md) and
[verification](runs/batch/auxiliary_decomposition_20261117_01/verification_zh.md).

After country return-rate validation and separate conversion-share labels were
added, C01/C41 were each executed once in a new serial batch. C01 returned
original `completed`, gold 9/9 and passed report checks (3 tools, 40,690 tokens,
13.21 seconds). C41 stopped at the unchanged observed-token budget (8 tools,
125,270 tokens, 24.98 seconds). Its retained pre-stop draft matches gold 9/9,
but report acceptance failed; it is not a completed answer.

The new conversion wording error includes the word `evidence`, which the existing
tool-action keyword gate misreads as missing query evidence. This caused repeated
queries despite complete overall/source data. The model also retained forbidden
share/ranking prose. The code-generated facts correctly distinguish YouTube's
36.53% session weight from its 18.39% converted-session share. No post-run code
repair or rerun was made; this unresolved interaction is preserved with the
original artifacts. All 66 offline tests passed, plus a focused report-format
test, but those did not cover the wording-to-tool-action interaction. See
[summary](runs/batch/return_country_conversion_shares_20261117_01/summary.md) and
[verification](runs/batch/return_country_conversion_shares_20261117_01/verification_zh.md).

With explicit missing-query routing, one further C41 execution returned original
`failed_checks`, gold 9/9 and failed report acceptance. Both executed feedback
revisions used `NONE`, with no tool call after the first draft. It used 4 tools
(including one initial rejected SQL), 7 model requests, 74,924 tokens (72,742
input; 2,182 output), 33.68 seconds Agent time and 47.95 seconds batch wall time.
There was no HTTP error, timeout or budget stop. The remaining failure is the
existing prose rule: the final model explanation still says `share of sessions`,
although shares are reserved for code-generated statements. This is not a
completed report. All 67 offline tests passed, including wording-error versus
missing-view routing. No automatic rerun occurred. See
[verification](runs/batch/text_only_revision_20261117_01/verification_zh.md).

With query-consistent session share wording allowed, one further C41 execution
returned original `failed_checks`, gold 9/9 and failed report acceptance. Session
share wording passed the new denominator/source/direction checks; the remaining
error was the unchanged ranking rule rejecting `dominant channel`. It used
3 tools, 6 model requests, 64,749 tokens (62,960 input; 1,789 output), 48.69
seconds Agent time and 62.98 seconds batch wall time. No tools ran after the
first draft, and no HTTP error, timeout, budget stop or rerun occurred. All 68
offline tests and a focused final phrase test passed. See
[verification](runs/batch/session_share_validation_20261117_01/verification_zh.md).

With a neutral model-facing candidate label and literal-source-name instructions,
one further C41 execution returned original `failed_checks`, gold 9/9 and failed
report acceptance. The model removed the previous role phrase but still wrote
`YouTube as the main driver` in its conclusion, so the unchanged ranking guard
rejected it. It used 3 tools, 6 model requests, 65,420 tokens (63,490 input;
1,930 output), 31.43 seconds Agent time and 47.29 seconds batch wall time.
Both feedback revisions used `NONE`, with no extra queries. All 69 offline tests
passed; no HTTP error, timeout, budget stop or rerun occurred. These instruction
changes did not fully solve report naming compliance. See
[verification](runs/batch/named_channel_prose_20261117_01/verification_zh.md).

With code-generated conversion source fact sentences, one fresh C41 execution
returned original `completed`, `checks=[]`, gold 9/9 and passed independent report
acceptance. It used 3 tools, 4 model requests and 38,211 tokens (37,069 input;
1,142 output), with 16.00 seconds Agent time and 31.79 seconds batch wall time.
There were no feedback revisions, reruns, HTTP errors or timeouts. The report
uses queried YouTube facts; all original model fields remain unchanged in the
saved prediction except the existing three code-bound headline additions.
All 70 offline tests passed. Raw prose also happened to pass its audit checks
in this execution; the bad-raw-prose presentation safeguard is covered offline.
See [verification](runs/batch/code_channel_facts_20261117_01/verification_zh.md).

The five-case revenue-path repair batch executed C01, C07, C11, C18 and C46 once
each. C01/C11/C18/C46 returned original `completed`, gold 9/9 and passing report
checks. C07 now selects `channel_traffic_spike / traffic_source / Email` and rejects
the Google-growth hypothesis (gold 9/9), but its original `failed_checks` and
failed report acceptance are retained: model conclusion/evidence still contain
ranking and contribution wording. It was not repaired or rerun after execution.

C18 requested the missing browser view in the first feedback revision; C46
requested its named-channel session view even without an overall anomaly. The
batch used 16 tools, 26 model requests and 287,460 reported tokens (277,919 input;
9,541 output), with 143.47 seconds total Agent time and 284.92 seconds batch wall
time. All 76 offline tests passed. There were no HTTP errors, timeouts or query
errors. These are five individual executions, not a stability estimate or general
semantic report grading. See
[verification](runs/batch/revenue_path_repairs_20261117_01/verification_zh.md).

With code-generated revenue channel conclusions and separate hypothesis evidence,
one further C07 execution returned original `failed_checks`, gold 8/9 and passing
report consistency. Its retained `channel_traffic_drop` label contradicts Email's
queried session growth; gold expects `channel_traffic_spike`. The code preserves
that model judgment instead of correcting it. Raw ranking/contribution prose is
retained for audit, while the report displays Email facts for the conclusion and
Search facts for the hypothesis evidence. The existing two feedback revisions
did not correct the cause label, and no rerun or post-run repair occurred.

This execution used 2 tools, 5 model requests and 53,034 reported tokens (49,362
input; 3,672 output), with 43.02 seconds Agent time and 72.59 seconds batch wall
time. All 78 offline tests passed. There were no HTTP errors, timeouts or query
errors. Only `reporting.py` changed among execution sources since the previous
five-case batch; settings and structured decisions were preserved. See
[verification](runs/batch/revenue_channel_facts_20261117_01/verification_zh.md).

With explicit main-channel session-direction feedback, one further C07 execution
returned original `completed`, `checks=[]`, gold 9/9 and passing report checks.
The model first chose `mix_shift`; one existing feedback revision stated Email's
276 sessions versus its eight-week mean of 125.25 (+120.36%) and the supported
`channel_traffic_spike` label. The next model JSON selected that label itself;
code did not replace the structured judgment. No query was added in the revision.

It used 3 tools, 5 model requests and 55,088 reported tokens (52,646 input;
2,442 output), with 28.81 seconds Agent time and 63.43 seconds batch wall time.
All 80 offline tests passed. There were no HTTP errors, timeouts or query errors,
and no full-run retry or post-run code repair. Only `single_agent.py` changed
among execution sources since the previous C07 run; low, 600 seconds and logging
remain unchanged. See
[verification](runs/batch/channel_direction_feedback_20261117_01/verification_zh.md).

With question-led decomposition routing, dictionary-alias decline hypotheses and
driver-independent hypothesis facts, C06/C21/C46 were each executed once in a
new serial batch. All three returned original `completed`, `checks=[]`, gold 9/9
and passing report consistency. C21 queried revenue decomposition before its
first draft; one existing feedback revision corrected the component cause to
`aov_drop_basket_size / revenue_decomposition / units_per_order`. The missing-query
fallback itself is covered by the saved-failure diagnostic and offline tests.

C06's displayed hypothesis facts use Search/Adwords separately from the Facebook
revenue driver. C46 displays Facebook hypothesis facts while retaining
`no_anomaly / main_driver=null`. Both raw model texts still contain contribution
wording, which remains available for audit; no structural decision was overwritten.
The batch used 10 tools, 16 model requests and 177,572 reported tokens (172,083
input; 5,489 output), with 82.97 seconds Agent time and 119.15 seconds batch wall
time. All 83 offline tests passed. Low, 600 seconds, logging and the existing
revision cap are unchanged. There were no HTTP errors, timeouts, query errors or
full-run retries. This is a three-case check, not a new eight-case acceptance or
stability estimate. See
[verification](runs/batch/question_evidence_20261117_01/verification_zh.md).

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

## Score a saved train-case run

The generic offline evaluator selects gold by `case_id` and checks the run's
case ID, snapshot ID and original question before scoring. `--case` is an alias
of `--case-id`. It makes no model calls and produces `gold_check.json` and
`evaluation.md`; a nonzero exit means the run did not pass full acceptance.

Only an explicitly proposed cause in the original question is a user hypothesis.
For a general question without one, the model returns empty `hypothesis` and
`evidence`, with `verdict="not_applicable"`. The offline scorer accepts this
representation for explicit gold `hypothesis_check: null`, preserving both raw
values and a comparison note. An invented hypothesis, `supported`/`rejected` or
a missing verdict does not receive that credit; explicit gold verdicts stay strict.

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/evaluate_case.py --case-id C07 --run runs/C07/case_eval_mwjms14b
.\.venv\Scripts\python.exe -X utf8 scripts/evaluate_case.py --case-id C11 --run runs/C11/case_eval_mwjms14b
```

Run report acceptance separately from the nine structured gold fields:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/check_report.py --run runs/C46/<run-id>
```

This writes `report_check.json` and `report_check.md`, exits nonzero on failure,
and leaves the original runtime status unchanged. Full acceptance requires
original `completed`, gold 9/9 and a separately passed report check.

The cross-case check used unchanged Agent code and settings, one full run each.
C07 returned original `completed`, gold 9/9, 3 tools, 32,252 tokens and 21.04
seconds. C11 returned `failed_checks`, 4 tools, 67,347 tokens and 57.23 seconds:
its SQL returned `current_revenue` / `comparison_revenue` while the headline
binder requires `current_value` / `comparison_value`. No bound system prediction
was produced, so its gold score is N/A. Both runs had no observed HTTP errors or
timeouts. All 26 offline tests passed. See the
[C07/C11 summary](reports/single_agent/c07_c11_case_eval_mwjms14b/summary_zh.md).

Headline binding and the numeric report now accept `current_revenue` /
`comparison_revenue`, preferring canonical overall columns. Three separate
one-row, one-column headline queries are also accepted, with a source evidence
ID for each value. Finite-number checks, revenue metric checks and full channel
reconciliation remain in place. All 31 offline tests pass, and replaying the
original C11 SQL confirms the aliases bind identically in JSON and report.

Two fresh C11 attempts still returned original `failed_checks`, with no bound
prediction and gold N/A. The first exposed the separate-query binding gap. In
the second, the model rewrote the attribution template and omitted the overall
headline columns; a later average query also omitted its alias. The latest run
used 5 tools, 8 model requests, 82,436 reported tokens and 44.19 seconds. Both
attempts had no observed HTTP error or timeout and consumed 149,604 tokens in
total. Low, the 600-second deadline, logging and other Agent settings remain
unchanged. This does **not** meet `completed` plus gold 9/9. See the
[C11 binding verification](runs/C11/low_headline_alias_split_mwjnnpvn/verification_zh.md).

Missing overall evidence now explicitly requests `run_sql` with the full existing
`revenue_attribution_query_template`, replacing only the original country and
retaining every CTE and SELECT column. This uses the existing required-tool-action
path; no new tool, retry loop or model setting was added. All 32 offline tests pass.

One fresh C11 run returned original `completed`, `checks=[]`, but gold **8/9**:
the model invented a user Search hypothesis and marked it `supported`, while the
question supplied no specific cause hypothesis (gold verdict lookup is null).
The three totals, root cause and Search driver all matched. The run used 3 tools,
4 model requests, 31,889 reported tokens and 22.26 seconds, with no SQL error,
HTTP error or timeout. It executed the full template on its first attempt, so
the new feedback branch was exercised only offline; this single run does not
show that feedback caused the improved completion status. Low, the 600-second
deadline and logging remain unchanged. See the
[C11 template-feedback verification](runs/C11/low_full_template_feedback_mwjo38z3/verification_zh.md).

After the no-hypothesis instruction and null-gold compatibility correction, one
fresh C11 run returned original `completed`, `checks=[]` and gold **9/9**.
The raw model output itself used empty hypothesis/evidence and `not_applicable`.
It used 4 tools, 6 model requests, 59,090 reported tokens and 34.90 seconds, with
no SQL error, HTTP error or timeout. One existing same-Agent revision corrected
a `mix_shift` draft to `channel_traffic_drop`; all requests are included in those
statistics. All 34 offline tests pass. Low, the 600-second deadline, logging and
other settings remain unchanged. The earlier 8/9 run is preserved. See the
[C11 final verification](runs/C11/low_no_hypothesis_mwjopxe3/verification_zh.md).

An unchanged-code C46 coverage run returned original `failed_checks`, gold 6/9,
6 tools, 9 model requests, 103,381 reported tokens and 46.18 seconds. It correctly
reported `anomaly_exists=false` and matched the totals and hypothesis verdict,
but still selected `mix_shift` and Search instead of `no_anomaly` with no driver.
Two existing same-Agent revisions did not correct that result. There were no SQL
errors, HTTP errors or timeouts during the full run. A preceding process failed
on a DuckDB allocation during startup, before any model request or analysis tool
call; the original configuration then passed a startup check. Both records are
retained. See the [C46 coverage verification](runs/C46/coverage_retry_mwjq0b6x/verification_zh.md).

After the no-anomaly correction and explicit-hypothesis reminder, a fresh C46
run returned original `completed`, `checks=[]` and gold **9/9**. The raw model
returned `no_anomaly`, a null driver and `rejected` for the retained Facebook
concern. It used 5 tools, 7 model requests, 65,406 reported tokens and 42.21
seconds, with no SQL error, HTTP error or timeout. One existing feedback revision
obtained the missing comparison headline through the complete revenue template.
All 35 offline tests pass. An earlier attempt in this task completed with 8/9
because it erased the hypothesis; it remains intact. Both attempts consumed
137,332 reported tokens. Low, the 600-second deadline, logging and other settings
remain unchanged. The report still mentions unsubstantiated calendar effects
and incorrectly says no channel dominates the delta; structured 9/9 is not a
full narrative score. See the
[C46 final verification](runs/C46/low_no_anomaly_hypothesis_mwjqlzxi/verification_zh.md).

After calendar/contribution ownership and separate report acceptance were added,
a fresh C46 run returned original `completed`, `checks=[]`, gold **9/9** and
`report_consistency_passed=true`. The United States scope has no matching
documented calendar event; code reports Search's **53.46%** contribution to the
overall change versus the eight-week mean, while keeping `no_anomaly` and a null
driver. Five channel totals reconcile with the headline for all three periods.
The final report keeps money, sessions and percentage units separate.

This run used 6 tools, 9 model requests, 111,238 reported tokens (104,152 input,
7,086 output) and 60.22 seconds. Two existing same-Agent revisions corrected
anomaly/mix-shift/driver and prose errors. There were no SQL errors, HTTP errors
or timeouts. All 40 offline tests pass. Low, the 600-second deadline, budgets and
request logging remain unchanged. The checks target calendar country/time,
code-generated contributions and controlled report consistency; they are not a
general semantic judge or a stability estimate.

A preceding full attempt had gold 9/9 but original `failed_checks` and failed
report acceptance, consuming 50,238 tokens. Its model kept ranking prose and its
partial channel SQL could not support the code-generated paragraph. Feedback now
names the offending prose fields and requests the existing complete SQL template
when channel columns are missing. The successful run already had the required
channel columns; that missing-column feedback path is covered offline, not shown
to have been exercised in this run. An earlier attempt ended without a result,
leaving one request-start record and unknown usage/cause. Both originals remain
intact. The two runs with known usage consumed 161,476 tokens; the interrupted
request is additional unknown usage. See the
[C46 report verification](runs/C46/low_report_feedback_mwjst1/verification_zh.md),
[report acceptance](runs/C46/low_report_feedback_mwjst1/report_check.md) and
[published report](runs/C46/low_report_feedback_mwjst1/report.md).

## C18 coverage observation

One full C18 run on unchanged commit `4db9c3c` returned original
`failed_checks`, gold **4/9**, and failed separate report consistency. It used
7 tools, 10 model requests, 118,302 reported tokens (112,892 input, 5,410 output)
and 44.36 seconds. There were no SQL execution errors, HTTP errors or timeouts.
Low, the 600-second deadline, logging and all other settings were preserved.

The headline SQL averaged nine weeks including the current week, while the channel
SQL used eight-week sums instead of means. Two existing same-Agent revisions
repeated session queries without fixing those revenue queries. The model selected
`channel_traffic_drop` / Organic and supported the traffic hypothesis; gold is
`funnel_conversion_drop` / `browser=Chrome` with the hypothesis rejected. The
report guard also caught calendar prose and unreconciled contribution totals.
The failed report is diagnostic output, not accepted findings. No code was changed
and no additional full run was made. See the
[C18 verification](runs/C18/coverage_ac3d19b1/verification_zh.md).

After the revenue/browser corrections, a fresh full C18 run returned original
`completed`, `checks=[]`, gold **9/9** and passed separate report consistency.
The raw model selected `funnel_conversion_drop`, `browser=Chrome`, and rejected
the traffic-loss hypothesis. Revenue was 37,457.83 versus an eight-week mean of
41,619.68625. Chrome sessions were 970 versus a mean of 975.75, while conversion
fell to 22.58% from a mean of 28.48%. Overall and channel baselines reconcile;
the report contains 41 typed facts with separate money/session/percentage units.

The final run used 5 tools, 8 model requests, 97,500 reported tokens (93,984 input,
3,516 output) and 37.68 seconds, including two existing same-Agent revisions.
All 48 offline tests pass; low, 600 seconds, logging and request/tool budgets
remain unchanged. There were no SQL execution errors, HTTP errors or timeouts.

Six earlier attempts after the initial 4/9 coverage run failed while exposing
mechanism misreadings, stale categorical fields, confusion between a rejected
hypothesis and target anomaly, a prose false positive, and an invalid driver
dimension. All originals are retained. These seven development runs consumed
745,808 reported tokens in total, excluding the previous coverage run's 118,302
tokens. The observed-token limit is checked between requests; two failed runs
crossed 120,000 tokens in their final request without another request afterwards.
This is one successful execution, not a stability estimate. See the
[final C18 verification](runs/C18/low_browser_schema_07/verification_zh.md),
[report acceptance](runs/C18/low_browser_schema_07/report_check.md), and
[published report](runs/C18/low_browser_schema_07/report.md).

## C21 coverage observation

One full C21 run on unchanged commit `f31d81c` returned original `failed_checks`,
gold **5/9**, and failed separate report consistency. It used 4 tools, 7 model
requests, 79,135 reported tokens (76,521 input, 2,614 output) and 32.68 seconds.
There were no SQL execution errors, HTTP errors or timeouts. Low, 600 seconds,
logging and all other settings were preserved; no extra full run was made.

The three revenue totals and anomaly flag matched gold. The Agent stayed on a
Search traffic-drop explanation despite stable sessions and did not query the
orders/units/price decomposition. Gold is `aov_drop_basket_size` with
`revenue_decomposition=units_per_order`; that derived dimension is absent from
the current dictionary/output-schema enum. It also invented a user hypothesis
and kept channel-contribution prose. These are recorded gaps, not fixes in this
coverage run. See the [C21 verification](runs/C21/coverage_3afaab96/verification_zh.md).

After adding the derived dimension, revenue-identity tool and general-why schema
constraint, one fresh full C21 run returned original `completed`, `checks=[]`,
gold **9/9** and passed separate report consistency, without feedback revisions.
The raw model selected `aov_drop_basket_size` / `revenue_decomposition=units_per_order`
and empty hypothesis/evidence with `not_applicable`. Orders changed about +0.97%,
units per order -21.30% and average unit price +1.17% against the identity reference.
Weekly and baseline revenue identities reconcile; an independent orders-table
query confirms the nine weekly order counts. The report has 31 typed facts.

This run used 4 tools, 5 model requests, 49,609 reported tokens (48,638 input,
971 output) and 16.23 seconds. There were no SQL execution errors, HTTP errors
or timeouts. All 51 offline tests pass. Low, the 600-second deadline, error logging
and request/tool budgets remain unchanged; the original 5/9 run is preserved.
See the [C21 final verification](runs/C21/low_revenue_decomposition_01/verification_zh.md),
[report check](runs/C21/low_revenue_decomposition_01/report_check.md), and
[published report](runs/C21/low_revenue_decomposition_01/report.md).

## C01 coverage observation

One full C01 run on unchanged commit `53283b2` returned original `completed`,
`checks=[]`, but did not answer the original task: the Agent switched from a
site-wide return-rate investigation to United States revenue and `no_anomaly`.
It used 5 tools, 8 model requests, 100,291 reported tokens (95,634 input, 4,657
output) and 46.37 seconds, including two existing same-Agent revisions. There
were no SQL execution errors, HTTP errors or timeouts. Low, 600 seconds and
logging were preserved; no additional model run was made.

The official scorer stopped on `KeyError: relative` because C01 gold supplies
absolute tolerance only. A separate run-local comparator used the specified
`absolute=0.005` and the same nine fields, yielding **1/9** (only no-hypothesis
handling matched). This is a supplemental offline score, not a successful
official evaluation. Neither the solving code nor the production scorer was
changed. Gold expects `return_rate`, `category_return_spike`, `category=Jeans`.

Internal report consistency passed for the wrong revenue report; it did not
check that the original target metric and all-country scope were preserved.
Missing ratio-headline aliases and generic revenue feedback preceded the task
switch. Original files remain intact. See the
[C01 verification](runs/C01/coverage_e43ace4b/verification_zh.md) and
[supplemental comparison](runs/C01/coverage_e43ace4b/manual_evaluation.md).

After the return-rate target/query and tolerance fixes, a fresh full C01 run
returned original `completed`, `checks=[]`, production gold **9/9** and passed
independent report consistency. It retained site-wide `return_rate` and the raw
model chose `category_return_spike` / `category=Jeans`. Overall current/comparison/
eight-week rates are 10.8841%, 7.8371% and 8.2226%; Jeans rates are 45.0893%,
6.3348% and 7.2530%. Global/category/country counts reconcile. The report contains
117 rate/count facts with percentage units and no revenue facts.

The final run used 4 tools, 6 model requests, 74,135 reported tokens (73,222 input,
913 output) and 16.85 seconds. One existing same-Agent revision removed ranking
prose without another query. All 56 offline tests pass, including rejection of
the previous wrong-metric/wrong-scope report and absolute/relative/combined
tolerances. The production scorer now respects whichever tolerance gold supplies;
gold itself is unchanged. Low, 600 seconds, logging and other budgets are preserved.
No HTTP error, timeout or SQL execution error occurred in the final run.

A preceding invocation stopped before return-rate SQL because the newly captured
target was overwritten by a token-statistics loop variable; renaming that variable
fixed it. Its original stopped result and 14,465 tokens remain intact. This task's
two invocations consumed 88,600 reported tokens, excluding the previous coverage
run's 100,291 tokens. The final run's success is not a stability estimate. See the
[C01 final verification](runs/C01/low_return_rate_scope_fix_02/verification_zh.md),
[production evaluation](runs/C01/low_return_rate_scope_fix_02/evaluation.md), and
[report acceptance](runs/C01/low_return_rate_scope_fix_02/report_check.md).

## C41 conversion-rate verification

One full run after the minimal conversion-query fix genuinely returned original
`completed`, `checks=[]`, gold **9/9**, and independent report consistency passed.
It used **3/15 tools**, **5 model requests**, **49,739 tokens** (48,164 input,
1,575 output) and **48.73 seconds**. No SQL error, HTTP error or timeout occurred.
The existing same-Agent feedback revised one draft's ranking wording; it added
no query or Agent. All **59 offline tests** passed before execution.

The target stayed site-wide `conversion_rate`: current 23.84899%, comparison
28.37147%, eight-week mean 28.34017%. The selected mechanism is `mix_shift`,
`session_source=YouTube`; its conversion stayed near its own baseline while its
traffic weight rose from 12.45169% to 36.53106%. The channel-own-conversion
hypothesis is rejected. All 33 typed report facts retain session, percent or
percentage-point units. The report exposes the small difference between the
headline's mean weekly rate and the decomposition's weighted member reference.

Low, the 600-second total deadline, request logging and all other model/budget
settings remain unchanged. Gold is used only by the post-run evaluator, and no
case-specific member/value is encoded in the solver. This is one successful
training-case run and targeted report acceptance, not a stability estimate or
unrestricted semantic grading. Original failed coverage artifacts are unchanged.
See [verification](runs/C41/low_conversion_mix_01/verification_zh.md) and
[report](runs/C41/low_conversion_mix_01/report.md).

## C41 coverage observation

One full C41 run on unchanged commit `43417f0` returned original `failed_checks`,
`prediction=null`, and failed report acceptance. The production evaluator completed
normally, but gold is **N/A**, not 0/9, because there is no bound prediction.
The run used 4 tools, 7 model requests, 75,584 reported tokens (72,092 input,
3,492 output) and 151.03 seconds, including two existing same-Agent revisions.
No SQL execution error, HTTP error or timeout occurred. Low, 600 seconds,
logging and all other settings were preserved; no extra full run was made.

The metric stayed `conversion_rate`, but no site-wide headline evidence was
queried. Two `get_revenue("All")` calls treated All as a literal country and
returned no rows; `get_sessions("United States")` supplied only US channel data.
Generic headline feedback recommended revenue tools for this non-revenue task.
Gold expects `mix_shift`, `session_source=YouTube`, and rejection of the hypothesis
that a channel's own conversion deteriorated. Those are post-run references,
not findings established by this execution. No solving/scoring code was changed.
See the [C41 verification](runs/C41/coverage_f091fed6/verification_zh.md).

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

C06, C07, C11 and C46 have completed with 9/9 structured fields in individual runs.
The historical C06 result below is not a full narrative score or a stability
claim: its wording that Google did not drop is too strong (its revenue
was down about 0.7% WoW, while up about 1.0% versus baseline). Retain this issue
for later report-quality evaluation. Other `runs/` folders are development
attempts and should not be counted as a final benchmark.
