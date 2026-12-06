# LOOK / SIGNAL local app

From the repository root, run:

```powershell
.\.venv\Scripts\python.exe ui_server.py
```

Open `http://127.0.0.1:8767/`. The page must be served by `ui_server.py`;
opening `index.html` as a file cannot call the API.

The app investigates any supported question against one of the 38 available
**training** snapshots. C27 and C53 are only quick-fill examples. The target
week remains November 2–8, 2026. It launches
the existing two-agent workflow with the same 15-call budget and saves each run
under `runs/ui/`. Report and History read those saved results. A clarification
or rejected write request appears in the conversation with zero model calls.
History lists UI runs; Human review lists pending memory candidates and UI runs
that need handoff. Approval requires a reviewer's name and a new, human-written
rule. The API never sends credentials, database paths, gold labels, or test cases
to the browser. The server binds to this computer's loopback address only.
