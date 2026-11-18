# Minimal fixed SQL playbook

This baseline uses no LLM, API key, ADK runner or model feedback. It accepts a public
question and a read-only DuckDB snapshot. Case IDs select inputs and output folders;
the decision function never receives a case ID, gold record or injection definition.

## Reused components

- Main branch: scripts/build_cases.py::series_sql, with the shared metric dictionary,
  supplies the generic current/comparison/eight-prior-week headline SQL. Only the pure
  query builder is called; build_case, main, hidden case configs and gold are unused.
- Existing QueryTools supplies read-only execution, private-column protection,
  SQL timeout, schema/session/rate/revenue queries and the same 15-call budget.
- Existing check_prediction, report_facts, render_report, gold evaluator and independent
  report checker are reused. The renderer adds a playbook heading only when the
  prediction is tagged sql_playbook; existing single-agent reports retain their heading.

## Fixed rules and current scope

The first sentence binds the headline metric, country and department from public
dictionary aliases. Later explicit hypothesis sentences do not narrow that target.
There is no query repair, alternative-query search or automatic rerun.

- All paths call get_schema and the main branch's generic headline SQL.
- Revenue always queries channel revenue, revenue factors, channel sessions and browser
  sessions; department revenue also queries categories. The fixed rule order is:
  a same-direction basket/price factor, then stable-traffic browser conversion loss,
  then the revenue-contribution channel with a verified session increase/decrease.
- Return rate queries overall and category; conversion queries overall and session
  source; shipping days query overall and center; cancellation queries overall and
  country. Fixed contribution/rate/mix results choose the member and mechanism.
- Non-cancelled orders use the existing overall weekly tool. No-anomaly cases return
  a null driver. Calendar context is considered after the eight-week anomaly decision,
  using the existing country/time checks.
- Explicit named-channel, traffic-loss, own-conversion, price and fewer-orders concerns
  have predefined evidence checks. A general why question has no invented hypothesis.

This is a first baseline, verified on the twelve training cases listed below.
Department scope for non-revenue metrics, anomalous order-count attribution, and
anomaly mechanisms for other metrics (for example AOV or delivery days) are not
implemented. Uncovered mechanisms/hypotheses stop with saved evidence and an error;
they are not guessed or routed using gold. This is not a claim of coverage of all
38 training cases or any held-out case.

## Usage

Run from the repository root; Python dependencies are the existing environment.

    .\.venv\Scripts\python.exe -B -X utf8 sql_playbook.py --case C06 --split train --output runs/C06/playbook_manual

Use the existing serial batch/scoring entry with an explicit method:

    .\.venv\Scripts\python.exe -B -X utf8 scripts/run_batch.py --method sql_playbook --split train --cases C01 C06 C07 C11 C18 C21 C26 C31 C36 C41 C46 C51 --output runs/batch/playbook_manual

The batch default remains single_agent; split defaults to train. Gold is read only
by the evaluator after each solving process exits. The playbook writes the existing
result/query/report artifacts, zero model/token statistics and an empty request log.
Query failures, budget exhaustion and stopped cases remain in the batch summary.
Do not overwrite an existing output directory.

## Initial training acceptance

See runs/batch/sql_playbook_train_20261118_01/verification_zh.md and summary.md.
All twelve cases ran once and passed completed + gold 9/9 + report consistency.
No held-out run or test-gold read was performed. Offline tests and access-audit
records are retained alongside this batch.
