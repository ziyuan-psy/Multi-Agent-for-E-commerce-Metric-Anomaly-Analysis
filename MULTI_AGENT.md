# Investigator + Verifier

`multi_agent.py` uses `multi_investigator.py`, `multi_agent_tools.py`, and
`multi_reporting.py` for its Investigator, SQL tools, and checks. They started
from the existing single-Agent implementation; the single-Agent command and
its original tools/reporting modules remain the comparison baseline.

After each Investigator draft, a separate ADK Verifier reads only the original
question, draft JSON, and aggregate SQL tool trace. It has no tools and receives
no case configuration, injection labels, gold output, or prior-case memory. It
returns `pass` or an actionable `revise` decision. The Investigator can revise
once in the same case session. Both agents share one `QueryTools` instance and
the existing 15-call SQL/tool ceiling. Programmatic checks still have final
authority over numeric and report consistency.

For a revenue question about prices or stable orders/units, the workflow
requires revenue decomposition evidence. An observed unit-price decline also
requires a category breakdown before attributing the loss. For a session-count
question, it requires the headline session count. Missing required evidence is
queried by code, recorded in the same trace, and charged to the shared 15-call
budget before the one Investigator revision. These rules use the question and
saved SQL trace, never the case's gold answer.

Run a train case after restoring its snapshot and configuring `.env`:

```powershell
.\.venv\Scripts\python.exe scripts\delta.py unpack snapshot_23
.\.venv\Scripts\python.exe scripts\load_snapshot.py data\snapshots\snapshot_23 --to-duckdb snap23.duckdb
.\.venv\Scripts\python.exe multi_agent.py --case C23
```

The run writes `result.json`, `queries.json`, `events.json`, `requests.jsonl`,
`report.md`, `chart.svg`, `state.json`, and `report_check.json`.
`result.json.verifier_reviews` and the events log show the review decision and
requested correction. `state.json` lists the hypotheses, evidence references,
review decisions, errors, and combined budget. Gold scoring is an offline step
after the solver exits:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_case.py --case C23 --run runs\C23\<run_id>
```

For a train batch, use `scripts/run_batch.py --method multi_agent --cases ...`.
Do not run the held-out test split while developing or tuning the workflow.

## Other proposal components

- The original fixed calendar and metric dictionary remain the source of KPI,
  period, and expected-pattern context. The overall KPI check acts as the
  detector; the Investigator chooses follow-up SQL based on the returned data.
- `QueryTools` runs on a read-only DuckDB connection with external access
  disabled and private columns removed. Its multi-agent per-run SQL cache avoids
  repeating identical successful SQL, but every cache hit still consumes one of
  the shared 15 tool calls. SQL errors and rejected calls also count.
- The two-agent entry point rejects explicit requests to insert, delete, or
  change database records or schema before opening the snapshot or calling a
  model. It records `rejected_request` and zero model/tool calls. The SQL tool
  independently accepts only a single read-only SELECT/CTE statement, including
  if a malicious instruction reaches the Investigator through text.
- Each two-agent run has a fresh ADK session. A successful train run appends a
  compact record to the local, ignored `runs/memory/train.jsonl` audit log.
  It also creates a **pending** candidate in `runs/memory/candidates/` with the
  source run, case, scope, draft conclusion, and SQL evidence IDs. These model
  conclusions are **never** read back into a prompt. A reviewer must inspect
  `source_run/queries.json`, write a reusable pattern in their own words, and
  approve or reject the candidate with `scripts/review_memory.py`. Only human-
  approved entries in `config/approved_memory.yaml` may be retrieved, and only
  when metric, country, snapshot, and validity dates match. This retrieval is
  disabled for the held-out split. The existing business-calendar patterns are
  also visible as curated context. `state.json.approved_memory_loaded` records
  exactly which additional approved patterns entered the Investigator's context;
  an empty list means none. The Verifier always sees only the question,
  draft, and aggregate query trace.
- If a question omits the KPI or requests a period outside the fixed complete-
  week calendar, the two-agent entry point writes `needs_clarification` with
  zero model/tool calls. A failed or unresolved run writes `handoff.md` with
  saved evidence IDs, draft hypotheses, verifier issues, tool errors, and
  suggested follow-up queries for a human analyst. Neither is scored as
  a successful answer.
- The report includes a code-generated SVG chart of the checked overall KPI:
  eight-week mean, previous week, and current week. No model-generated numbers
  enter the chart.

For an ad-hoc question on an existing DuckDB snapshot:

```powershell
.\.venv\Scripts\python.exe multi_agent.py --question "Why did revenue fall this week?" --database snap23.duckdb
```

For the local web UI, run `.\.venv\Scripts\python.exe ui_server.py` and open
`http://127.0.0.1:8767/`. The UI accepts a free-text question on any available
training snapshot; C27 and C53 are quick-fill examples. Reports and history come from saved two-agent runs.
It never serves held-out cases or gold labels. Human review reads pending
training candidates and requires a reviewer name and human-written rule.

For a terminal conversation, add `--interactive`. A missing KPI prompts for
the KPI; the program then continues with the clarified question. A more complex
ambiguity asks for a full revised question. Enter `cancel` to stop without a run:

```powershell
.\.venv\Scripts\python.exe multi_agent.py --question "Why did it drop?" --database snap23.duckdb --interactive
```

To review the local memory queue after a successful **train** run:

```powershell
.\.venv\Scripts\python.exe scripts\review_memory.py list
.\.venv\Scripts\python.exe scripts\review_memory.py show CANDIDATE_ID
.\.venv\Scripts\python.exe scripts\review_memory.py approve CANDIDATE_ID --reviewer "Your Name" --until 2026-12-31 --scope snapshot --text "Check basket size and unit price separately before attributing a revenue decline."
.\.venv\Scripts\python.exe scripts\review_memory.py reject CANDIDATE_ID --reviewer "Your Name" --reason "Not a reusable pattern"
```

Replace `CANDIDATE_ID` with the 12-character ID shown by `list`.
`snapshot` is the safest approval scope and the default. `metric-country`,
`metric`, and `global` broaden reuse; use them only for a genuinely general
rule. Approval writes a tracked YAML change for team review, but does not
commit or push it. The candidate queue stays local and ignored by Git. No
candidate is automatically approved, and held-out runs neither create nor read
investigation-memory candidates.

The case CLI is unchanged for evaluation. The batch runner records hashes for
the separate multi-Agent modules and selects the corresponding offline
validator; single-Agent and fixed-SQL runs keep their original validators.
Ad-hoc questions
are not given a case gold answer. The current calendar supports its named
complete weeks, not arbitrary date-range calculation. The workflow asks for
clarification rather than silently analyzing an unsupported period.
