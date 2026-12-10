# Open live demo

The existing GitHub Pages link remains a recorded, static demo. This deployment
creates a **separate public link** with the same three recorded cases plus a
**Live question** option. Recorded C01, C23, and C32 reports and their preset
follow-ups read `ui_preview/hybrid/saved.json` in the browser. They never call
the model or consume the live quota. A live investigation runs the actual two-agent
Python workflow against a selected training snapshot and allows a first question
plus two follow-ups. A refresh can recover the investigation while the free
service remains awake; it is lost if Render restarts or spins down the service.

## Before creating the service

Commit and push the reviewed deployment files and the current two-agent code to
your team repository. Do not commit `.env`, API keys, local DuckDB files, or run
logs. The Docker build includes only the public training-case list and ten
training snapshots: C01, C13, C17, C23, C27, C32, C36, C41, C46, and C53. It does not include held-out cases
or gold answers.

## Render setup

1. In Render, create a new **Blueprint** from the repository's `render.yaml`
   on `feature/live-multiturn-demo`. This configuration uses a Free web service
   with temporary local state and no persistent disk; it should not require
   payment details for Render compute.
2. Enter `OPENAI_API_KEY` in Render's secret prompt. Do not put it in GitHub,
   a URL, or browser JavaScript. `DEMO_OPEN_ACCESS=1` makes the site and live
   question endpoint public; an existing `DEMO_ACCESS_PASSWORD` is ignored.
3. Wait for a successful deploy and open the new `onrender.com` link over HTTPS.
   `GET /healthz`, pages, and investigation endpoints are public.

The configured **four model-backed turns are a per-process total**, shared by
all viewers. The count and investigation history reset whenever Render restarts
or spins down the Free service. Only one live investigation runs at
a time. Each investigation has 15 cumulative SQL/tool calls, 24 model calls,
240,000 observed tokens, and at most two follow-ups. Checked numeric facts
can answer a follow-up without another model-backed turn or quota charge.
Increasing `DEMO_MAX_RUNS` raises the per-process allowance. The public service disables memory approval and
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

The free service sleeps after 15 minutes without traffic; waking it can take
about a minute. Its local files, run history, and quota counter are not durable.
The quota resets when this free service restarts, so it is not a durable spending
limit. Set a spending cap with the model-key provider if available and turn off
`DEMO_OPEN_ACCESS` after the presentation if you no longer want anonymous live
questions. The model key may incur separate charges even though Render compute
is Free. The recorded GitHub Pages demo remains available without Python.
