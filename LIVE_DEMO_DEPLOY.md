# Protected live demo

The existing GitHub Pages link remains a recorded, static demo. This deployment
creates a **separate protected link** with the same three recorded cases plus a
**Live question** option. Recorded C01, C23, and C32 reports and their preset
follow-ups read `ui_preview/hybrid/saved.json` in the browser. They never call
the model or consume the live quota. A live investigation runs the actual two-agent
Python workflow against a selected training snapshot and allows a first question
plus two follow-ups. The browser remembers its investigation ID after refresh.

## Before creating the service

Commit and push the reviewed deployment files and the current two-agent code to
your team repository. Do not commit `.env`, API keys, local DuckDB files, or run
logs. The Docker build includes only the public training-case list and ten
training snapshots: C01, C13, C17, C23, C27, C32, C36, C41, C46, and C53. It does not include held-out cases
or gold answers.

## Render setup

1. In Render, create a new **Blueprint** from the repository's `render.yaml`.
   This configuration uses a paid web service and a 1 GB persistent disk at
   `/var/data`. The disk stores the total run count, live run history, and
   investigation threads.
2. Enter `OPENAI_API_KEY` and a unique, 16+ character
   `DEMO_ACCESS_PASSWORD` in Render's secret prompts. Do not put either value
   in GitHub, a URL, or browser JavaScript. Share the demo password only with
   the intended viewers. The HTTP Basic username is `demo`.
3. Wait for a successful deploy and open the new `onrender.com` link over HTTPS.
   `GET /healthz` is intentionally public for health checks; all pages and
   investigation endpoints require the password.

The configured **eight model-backed turns are a lifetime total**, shared by
all viewers and preserved across restarts. Only one live investigation runs at
a time. Each investigation has 15 cumulative SQL/tool calls, 24 model calls,
240,000 observed tokens, and at most two follow-ups. Checked numeric facts
can answer a follow-up without another model-backed turn or quota charge.
Increasing `DEMO_MAX_RUNS` raises the total lifetime allowance; it does not
reset the number already used. The public service disables memory approval and
does not load past investigation memory.

## Check before presenting

1. Open a recorded case and its follow-up. Confirm the report appears and the
   displayed live-run allowance does not decrease.
2. Select **Ask a new question**, choose C23, and ask “Why did revenue drop?”
   Wait for a checked report. Ask “How much did basket size change?” and confirm
   the answer cites the previous evidence without reducing the allowance.
   Ask “Which country contributed most?” and confirm a new country-revenue SQL
   query is checked by the Verifier using the remaining shared budget. Refresh
   and confirm the thread persists. Other follow-ups use the general two-agent
   investigation path and may return a human-review handoff when evidence is
   insufficient.
3. Ask for a different date, KPI, or database write and confirm it is declined
   before any model call. After two follow-ups, start a new investigation.
4. Keep the existing GitHub Pages link as a fallback if the model service is
   unavailable. Its three recorded cases still work without a model service.

The live model call may take much longer than the recorded case's seven-second
presentation delay. Render compute, the persistent disk, and model usage can
incur charges. A free Render web service cannot attach the persistent disk
needed to enforce a durable allowance.
