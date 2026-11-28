# Investigator + Verifier

`multi_agent.py` reuses the single-Agent Investigator, SQL tools, metric rules,
programmatic checks, and report writer. The existing `single_agent.py` command
remains the comparison baseline.

After each Investigator draft, a separate ADK Verifier reads only the original
question, draft JSON, and aggregate SQL tool trace. It has no tools and receives
no case configuration, injection labels, gold output, or prior-case memory. It
returns `pass` or an actionable `revise` decision. The Investigator can revise
once in the same case session. Both agents share one `QueryTools` instance and
the existing 15-call SQL/tool ceiling. Programmatic checks still have final
authority over numeric and report consistency.

For a revenue question about prices or stable orders, the review also requires
the revenue decomposition query before it can pass. This rule uses the question
and saved SQL trace, never the case's gold answer.

Run a train case after restoring its snapshot and configuring `.env`:

```powershell
.\.venv\Scripts\python.exe scripts\delta.py unpack snapshot_23
.\.venv\Scripts\python.exe scripts\load_snapshot.py data\snapshots\snapshot_23 --to-duckdb snap23.duckdb
.\.venv\Scripts\python.exe multi_agent.py --case C23
```

The run writes `result.json`, `queries.json`, `events.json`, `requests.jsonl`,
`report.md`, and `report_check.json`. `result.json.verifier_reviews` and the
events log show the review decision and requested correction. Gold scoring is
an offline step after the solver exits:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_case.py --case C23 --run runs\C23\<run_id>
```

For a train batch, use `scripts/run_batch.py --method multi_agent --cases ...`.
Do not run the held-out test split while developing or tuning the workflow.
