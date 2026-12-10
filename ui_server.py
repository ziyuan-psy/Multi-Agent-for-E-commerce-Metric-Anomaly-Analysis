"""Local UI/API for the two-agent investigator. Run from this repository."""
from __future__ import annotations

import argparse
import base64
from contextlib import closing
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import hmac
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from threading import Lock, Thread
from uuid import uuid4

from dotenv import dotenv_values
from memory_review import approve_candidate, list_candidates, load_candidate, reject_candidate
from live_threads import answer_from_facts, classify
from live_threads import dictionary as metric_dictionary
from multi_reporting import question_target

ROOT = Path(__file__).resolve().parent
DEMO_PUBLIC = os.environ.get("DEMO_PUBLIC") == "1"
STATIC = ROOT / "ui_preview" / ("hybrid" if DEMO_PUBLIC else "showcase")
STATE_DIR = Path(os.environ.get("DEMO_STATE_DIR", "")) if DEMO_PUBLIC else ROOT / "runs"
RUNS = STATE_DIR / ("runs" if DEMO_PUBLIC else "ui")
THREADS = STATE_DIR / "threads"
QUOTA_DB = STATE_DIR / "quota.sqlite3"
CANDIDATES = ROOT / "runs" / "memory" / "candidates"
APPROVED = ROOT / "config" / "approved_memory.yaml"
PUBLIC_CASES = [json.loads(line) for line in
                (ROOT / "gold" / "train" / "cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
TRAIN_CASES = [row["case_id"] for row in PUBLIC_CASES]
CASE_METRICS = {row["case_id"]: question_target(row["question"], metric_dictionary(ROOT))["metric"]
                for row in PUBLIC_CASES}
DEMO_PASSWORD = os.environ.get("DEMO_ACCESS_PASSWORD", "") if DEMO_PUBLIC else ""
DEMO_OPEN_ACCESS = os.environ.get("DEMO_OPEN_ACCESS") == "1"
DEMO_MAX_RUNS = int(os.environ.get("DEMO_MAX_RUNS", "8"))
DEMO_CASES = {case.strip() for case in os.environ.get("DEMO_SNAPSHOTS", "").split(",") if case.strip()}
SNAPSHOTS = {case_id: ROOT / f"snap{case_id[1:]}.duckdb" for case_id in TRAIN_CASES
             if not DEMO_CASES or case_id in DEMO_CASES}
RUN_ID = re.compile(r"[0-9a-f]{12}\Z")
CANDIDATE_ID = re.compile(r"[0-9a-f]{12}\Z")
_lock = Lock()
_active: str | None = None
MAX_TURNS = 3
MAX_THREAD_TOOLS = 15
MAX_THREAD_MODELS = 24
MAX_THREAD_TOKENS = 240_000


def _quota_used() -> int:
    with closing(sqlite3.connect(QUOTA_DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS quota (id INTEGER PRIMARY KEY CHECK (id = 1), used INTEGER NOT NULL)")
        con.execute("INSERT OR IGNORE INTO quota (id, used) VALUES (1, 0)")
        return con.execute("SELECT used FROM quota WHERE id = 1").fetchone()[0]


def _reserve_demo_run() -> bool:
    """Count accepted requests on the persistent disk before starting a model job."""
    with closing(sqlite3.connect(QUOTA_DB, timeout=10)) as con, con:
        con.execute("BEGIN IMMEDIATE")
        con.execute("CREATE TABLE IF NOT EXISTS quota (id INTEGER PRIMARY KEY CHECK (id = 1), used INTEGER NOT NULL)")
        con.execute("INSERT OR IGNORE INTO quota (id, used) VALUES (1, 0)")
        used = con.execute("SELECT used FROM quota WHERE id = 1").fetchone()[0]
        if used >= DEMO_MAX_RUNS:
            return False
        con.execute("UPDATE quota SET used = used + 1 WHERE id = 1")
        return True


def _read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _thread_file(thread_id: str) -> Path:
    if not RUN_ID.fullmatch(thread_id):
        raise ValueError("Unknown investigation.")
    path = THREADS / (thread_id + ".json")
    if not path.is_file():
        raise ValueError("Unknown investigation.")
    return path


def _thread_view(thread_id: str) -> dict:
    state = _read_json(_thread_file(thread_id), {})
    turns = state.get("turns", [])
    latest = turns[-1] if turns else {}
    result = {**state, "remaining_tool_calls": max(0, MAX_THREAD_TOOLS - state.get("tool_calls", 0)),
              "remaining_turns": max(0, MAX_TURNS - len(turns))}
    if latest.get("run_id"):
        result["run"] = _scoped_run_view(latest["run_id"], len(turns))
        result["run"]["question"] = latest["question"]
    return result


def _scoped_run_view(run_id: str, turn_number: int) -> dict:
    run = _run_view(run_id)
    prefix = f"T{turn_number}:"
    for row in run.get("facts", []):
        if row.get("evidence_id"):
            row["evidence_id"] = prefix + row["evidence_id"]
    for row in run.get("evidence", []):
        if row.get("id"):
            row["id"] = prefix + row["id"]
    if run.get("answer"):
        run["answer"] = re.sub(r"(?<![\w:])Q(\d+)\b", lambda match: prefix + match.group(0), run["answer"])
    return run


def _checked_context(state: dict) -> dict:
    checked = [turn for turn in state.get("turns", []) if turn.get("status") == "completed" and turn.get("run_id")]
    if not checked:
        return {}
    runs = [_scoped_run_view(turn["run_id"], state["turns"].index(turn) + 1) for turn in checked]
    last_report = next((run for run in reversed(runs) if run.get("prediction")), runs[-1])
    return {"original_metric": state.get("metric"), "original_question": state.get("turns", [{}])[0].get("question"),
            "checked_conclusion": (last_report.get("prose") or {}).get("conclusion", ""),
            "checked_facts": [{k: row.get(k) for k in ("scope", "metric", "current", "baseline", "comparison", "evidence_id")}
                              for run in runs for row in run.get("facts", [])][:45],
            "evidence_ids": [row.get("id") for run in runs for row in run.get("evidence", []) if row.get("ok")][:15]}


def _safe_run(run_id: str) -> Path:
    if not RUN_ID.fullmatch(run_id):
        raise ValueError("Unknown run.")
    path = RUNS / run_id
    if not path.is_dir():
        raise ValueError("Unknown run.")
    return path


def _public_evidence(trace: list[dict]) -> list[dict]:
    evidence = []
    for item in trace:
        if not item.get("evidence_id"):
            continue
        rows = item.get("rows") or []
        evidence.append({"id": item["evidence_id"], "tool": item.get("tool", "Query"),
                         "ok": bool(item.get("ok")), "rows": rows[:3],
                         "row_count": len(rows), "truncated": bool(item.get("truncated")),
                         "error": item.get("error"), "query": item.get("query", "")})
    return evidence


def _run_view(run_id: str) -> dict:
    path = _safe_run(run_id)
    job = _read_json(path / "job.json", {})
    result = _read_json(path / "result.json")
    if result is None:
        return {"id": run_id, "status": job.get("status", "running"),
                "question": job.get("question", ""), "snapshot": job.get("snapshot", ""),
                "message": job.get("message", ""), "tool_calls": 0}
    return {"id": run_id, "status": result.get("status", "stopped"),
            "question": result.get("question", job.get("question", "")),
            "snapshot": job.get("snapshot", ""), "tool_calls": result.get("stats", {}).get("tool_calls", 0),
            "max_tool_calls": result.get("stats", {}).get("max_tool_calls", 15),
            "checks": result.get("checks", []), "prediction": result.get("prediction"),
            "prose": result.get("report_prose", {}),
            "answer": result.get("answer"),
            "reviews": result.get("verifier_reviews", []),
            "target": result.get("question_target"),
            "facts": _read_json(path / "report_facts.json", []),
            "evidence": _public_evidence(_read_json(path / "queries.json", [])),
            "handoff": (path / "handoff.md").read_text(encoding="utf-8") if (path / "handoff.md").is_file() else ""}


def _run_summary(run_id: str) -> dict:
    run = _run_view(run_id)
    return {key: run[key] for key in ("id", "status", "question", "snapshot", "tool_calls")}


def _candidate_view(candidate_id: str) -> dict:
    if not CANDIDATE_ID.fullmatch(candidate_id):
        raise ValueError("Unknown memory candidate.")
    candidate = load_candidate(CANDIDATES, candidate_id)
    source = Path(candidate.get("source_run", ""))
    runs_root = (ROOT / "runs").resolve()
    trace = []
    if source.is_dir() and source.resolve().is_relative_to(runs_root):
        trace = _read_json(source / "queries.json", [])
    return {key: candidate.get(key) for key in ("id", "status", "case_id", "snapshot_id",
            "question", "metric", "country", "draft_cause", "draft_conclusion",
            "evidence_ids")} | {"evidence": _public_evidence(trace)}


def _launch(run_id: str, question: str, snapshot: str):
    global _active
    path = RUNS / run_id
    country_followup = bool(prior.get("original_metric") == "revenue" and
        re.search(r"\bwhich\s+country\b|\bcountry\b.{0,40}\b(?:contribut|largest|biggest|most)\b", question, re.I))
    program = "live_followup.py" if country_followup else "multi_agent.py"
    command = [sys.executable, str(ROOT / program), "--question", question,
               "--database", str(SNAPSHOTS[snapshot]), "--output", str(path)]
    try:
        completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                   timeout=660, check=False)
        (path / "process.log").write_text(completed.stdout + "\n" + completed.stderr,
                                           encoding="utf-8")
        if not (path / "result.json").is_file():
            _write_json(path / "job.json", {"status": "stopped", "question": question,
                "snapshot": snapshot, "message": "Investigation stopped before producing a report. Check the local server log."})
    except (OSError, subprocess.TimeoutExpired) as error:
        _write_json(path / "job.json", {"status": "stopped", "question": question,
            "snapshot": snapshot, "message": str(error)[:300]})
    finally:
        with _lock:
            if _active == run_id:
                _active = None


def _launch_thread(thread_id: str, run_id: str, question: str, snapshot: str, prior: dict,
                   remaining_tools: int, remaining_models: int, remaining_tokens: int):
    global _active
    path = RUNS / run_id
    command = [sys.executable, str(ROOT / "multi_agent.py"), "--question", question,
               "--database", str(SNAPSHOTS[snapshot]), "--output", str(path)]
    if prior:
        context_file = path / "prior_context.json"
        _write_json(context_file, prior)
        command.extend(["--prior-context", str(context_file)])
    environment = {**os.environ, "DEMO_TOOL_LIMIT": str(remaining_tools),
                   "DEMO_MODEL_CALL_LIMIT": str(remaining_models),
                   "DEMO_TOKEN_LIMIT": str(remaining_tokens), "DEMO_DISABLE_MEMORY": "1"}
    try:
        completed = subprocess.run(command, cwd=ROOT, env=environment, capture_output=True,
                                   text=True, timeout=660, check=False)
        (path / "process.log").write_text(completed.stdout + "\n" + completed.stderr,
                                           encoding="utf-8")
        if not (path / "result.json").is_file():
            _write_json(path / "job.json", {"status": "stopped", "question": question,
                "snapshot": snapshot, "message": "Investigation stopped before producing a report."})
    except (OSError, subprocess.TimeoutExpired) as error:
        _write_json(path / "job.json", {"status": "stopped", "question": question,
            "snapshot": snapshot, "message": str(error)[:300]})
    finally:
        with _lock:
            state = _read_json(_thread_file(thread_id), {})
            result = _read_json(path / "result.json", {})
            stats = result.get("stats", {})
            state["tool_calls"] += min(remaining_tools, max(0, int(stats.get("tool_calls", 0))))
            state["model_calls"] += max(0, int(stats.get("model_calls", 0)))
            state["total_tokens"] += max(0, int(stats.get("total_tokens", 0)))
            state["turns"][-1]["status"] = result.get("status", "stopped")
            state["status"] = state["turns"][-1]["status"]
            _write_json(_thread_file(thread_id), state)
            if _active == run_id:
                _active = None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def _json(self, status: int, data):
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            raise ValueError("Expected JSON request.")
        size = int(self.headers.get("Content-Length", "0"))
        if not 0 < size <= 8192:
            raise ValueError("Request is too large or empty.")
        data = json.loads(self.rfile.read(size))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def _authorized(self):
        if not DEMO_PUBLIC or DEMO_OPEN_ACCESS:
            return True
        header = self.headers.get("Authorization", "")
        try:
            scheme, encoded = header.split(" ", 1)
            user, password = base64.b64decode(encoded, validate=True).decode("utf-8").split(":", 1)
            if scheme.lower() == "basic" and hmac.compare_digest(user, "demo") and hmac.compare_digest(password, DEMO_PASSWORD):
                return True
        except (ValueError, UnicodeDecodeError, base64.binascii.Error):
            pass
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Investigation demo", charset="UTF-8"')
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def _same_origin(self):
        origin = self.headers.get("Origin", "")
        host = self.headers.get("Host", "")
        if DEMO_PUBLIC:
            return bool(host) and origin in ("", f"https://{host}", f"http://{host}")
        return origin in ("", f"http://{host}") and host in (
            f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/healthz":
            return self._json(200, {"status": "ok"})
        if not self._authorized():
            return
        try:
            if path == "/api/config":
                used = _quota_used() if DEMO_PUBLIC else 0
                return self._json(200, {"snapshots": [key for key, file in SNAPSHOTS.items() if file.is_file()],
                    "case_metrics": {key: CASE_METRICS.get(key) for key, file in SNAPSHOTS.items() if file.is_file()},
                    "ready": bool(os.environ.get("OPENAI_API_KEY") or dotenv_values(ROOT / ".env").get("OPENAI_API_KEY")),
                    "public_demo": DEMO_PUBLIC, "review_enabled": not DEMO_PUBLIC,
                    "runs_remaining": max(0, DEMO_MAX_RUNS - used) if DEMO_PUBLIC else None})
            if path == "/api/runs":
                if DEMO_PUBLIC:
                    return self._json(200, {"runs": []})
                directories = sorted((p for p in RUNS.iterdir() if p.is_dir() and RUN_ID.fullmatch(p.name)),
                                     key=lambda p: p.stat().st_mtime, reverse=True) if RUNS.is_dir() else []
                return self._json(200, {"runs": [_run_summary(p.name) for p in directories[:40]]})
            match = re.fullmatch(r"/api/runs/([0-9a-f]{12})", path)
            if match:
                return self._json(200, _run_view(match.group(1)))
            match = re.fullmatch(r"/api/threads/([0-9a-f]{12})", path)
            if match:
                return self._json(200, _thread_view(match.group(1)))
            match = re.fullmatch(r"/api/threads/([0-9a-f]{12})/turns/([1-3])", path)
            if match:
                state = _read_json(_thread_file(match.group(1)), {})
                index = int(match.group(2)) - 1
                if index >= len(state.get("turns", [])):
                    raise ValueError("Unknown turn.")
                turn = state["turns"][index]
                if not turn.get("run_id"):
                    raise ValueError("This answer reused earlier evidence.")
                run = _scoped_run_view(turn["run_id"], index + 1)
                run["question"] = turn["question"]
                return self._json(200, run)
            if path == "/api/memory":
                if DEMO_PUBLIC:
                    return self._json(403, {"error": "Memory review is unavailable in the shared demo."})
                records = sorted(list_candidates(CANDIDATES), key=lambda x: x.get("created_at", ""), reverse=True)
                return self._json(200, {"candidates": [{key: row.get(key) for key in
                    ("id", "status", "case_id", "question", "metric", "country", "created_at")}
                    for row in records[:40]]})
            match = re.fullmatch(r"/api/memory/([0-9a-f]{12})", path)
            if match:
                if DEMO_PUBLIC:
                    return self._json(403, {"error": "Memory review is unavailable in the shared demo."})
                return self._json(200, _candidate_view(match.group(1)))
            if path.startswith("/api/"):
                return self._json(404, {"error": "Not found."})
            return super().do_GET()
        except (OSError, ValueError, KeyError) as error:
            return self._json(404, {"error": str(error)})

    def do_POST(self):
        global _active
        if not self._authorized():
            return
        if not self._same_origin():
            return self._json(403, {"error": "Open this page through the local UI server."})
        try:
            data = self._body()
            if self.path == "/api/threads" or re.fullmatch(r"/api/threads/[0-9a-f]{12}/messages", self.path):
                is_first = self.path == "/api/threads"
                question = data.get("question", "")
                if not isinstance(question, str):
                    raise ValueError("Enter a question.")
                if is_first:
                    snapshot = data.get("snapshot")
                    if snapshot not in SNAPSHOTS or not SNAPSHOTS[snapshot].is_file():
                        raise ValueError("Select an available training snapshot.")
                    state = None
                else:
                    thread_id = self.path.split("/")[3]
                    state = _read_json(_thread_file(thread_id), {})
                    snapshot = state["snapshot"]
                    if data.get("snapshot") and data["snapshot"] != snapshot:
                        return self._json(409, {"error": "Select the other case and start a new investigation."})
                    if len(state["turns"]) >= MAX_TURNS:
                        return self._json(409, {"error": "This investigation reached its two follow-ups. Start a new one."})
                    if state["status"] != "completed":
                        return self._json(409, {"error": "Wait for a checked report before following up."})
                action, message, target = classify(question, ROOT, None if is_first else state["metric"])
                if action != "ok":
                    return self._json(200, {"status": action, "message": message})
                if is_first and target["metric"] != CASE_METRICS.get(snapshot):
                    return self._json(200, {"status": "new_thread", "message":
                        f"This case is for {CASE_METRICS[snapshot].replace('_', ' ')}. Select a matching case for this KPI."})
                if (not is_first and state.get("target", {}).get("country") and target.get("country")
                        and target["country"] != state["target"]["country"]):
                    return self._json(200, {"status": "new_thread", "message":
                        "That changes the country population. Start a new investigation for this scope."})
                if not is_first:
                    checked = [turn for turn in reversed(state["turns"])
                               if turn.get("status") == "completed" and turn.get("run_id")]
                    answer = next((value for turn in checked
                                   if (value := answer_from_facts(question, _scoped_run_view(
                                       turn["run_id"], state["turns"].index(turn) + 1)))), None)
                    if answer:
                        with _lock:
                            state = _read_json(_thread_file(thread_id), {})
                            if state["status"] != "completed" or len(state["turns"]) >= MAX_TURNS:
                                return self._json(409, {"error": "This investigation cannot accept another follow-up."})
                            state["turns"].append({"question": question.strip(), "status": "answered_from_evidence",
                                                   "answer": answer, "run_id": None})
                            state["status"] = "completed"
                            _write_json(_thread_file(thread_id), state)
                        return self._json(200, _thread_view(thread_id))
                with _lock:
                    if _active is not None:
                        return self._json(409, {"error": "An investigation is already running. Please wait."})
                    tools_left = MAX_THREAD_TOOLS - (state.get("tool_calls", 0) if state else 0)
                    models_left = MAX_THREAD_MODELS - (state.get("model_calls", 0) if state else 0)
                    tokens_left = MAX_THREAD_TOKENS - (state.get("total_tokens", 0) if state else 0)
                    if min(tools_left, models_left, tokens_left) <= 0:
                        return self._json(429, {"error": "This investigation reached its shared budget. Start a new one."})
                    if DEMO_PUBLIC and not _reserve_demo_run():
                        return self._json(429, {"error": "Demo model-call limit reached."})
                    thread_id = uuid4().hex[:12] if is_first else thread_id
                    run_id = uuid4().hex[:12]
                    (RUNS / run_id).mkdir(parents=True, exist_ok=False)
                    _write_json(RUNS / run_id / "job.json", {"status": "running", "question": question.strip(),
                                                              "snapshot": snapshot})
                    prior = {} if is_first else _checked_context(state)
                    analysis_question = question.strip()
                    if not is_first:
                        scope = state.get("target", {})
                        population = scope.get("country") or "site-wide"
                        analysis_question = (f"For {population} {state['metric'].replace('_', ' ')} in the fixed "
                                             f"Nov 2-8, 2026 week, answer this follow-up: {question.strip()}")
                    if is_first:
                        state = {"id": thread_id, "snapshot": snapshot, "metric": target["metric"],
                                 "target": target,
                                 "status": "running", "turns": [], "tool_calls": 0,
                                 "model_calls": 0, "total_tokens": 0}
                    state["turns"].append({"question": question.strip(), "status": "running", "run_id": run_id})
                    state["status"] = "running"
                    _write_json(THREADS / (thread_id + ".json"), state)
                    _active = run_id
                Thread(target=_launch_thread, args=(thread_id, run_id, analysis_question, snapshot,
                       prior, tools_left, models_left, tokens_left), daemon=True).start()
                return self._json(202, _thread_view(thread_id))
            if self.path == "/api/runs":
                if DEMO_PUBLIC:
                    return self._json(403, {"error": "Use the investigation thread endpoint."})
                question = data.get("question")
                snapshot = data.get("snapshot")
                if not isinstance(question, str) or not 0 < len(question.strip()) <= 1000:
                    raise ValueError("Enter a question of at most 1,000 characters.")
                if snapshot not in SNAPSHOTS or not SNAPSHOTS[snapshot].is_file():
                    raise ValueError("Select an available training snapshot.")
                with _lock:
                    if _active is not None:
                        return self._json(409, {"error": "An investigation is already running. Please wait for it to finish."})
                    if DEMO_PUBLIC and not _reserve_demo_run():
                        return self._json(429, {"error": "Demo investigation limit reached."})
                    run_id = uuid4().hex[:12]
                    RUNS.mkdir(parents=True, exist_ok=True)
                    path = RUNS / run_id
                    path.mkdir()
                    _write_json(path / "job.json", {"status": "running", "question": question.strip(),
                                                   "snapshot": snapshot})
                    _active = run_id
                Thread(target=_launch, args=(run_id, question.strip(), snapshot), daemon=True).start()
                return self._json(202, {"id": run_id, "status": "running"})
            match = re.fullmatch(r"/api/memory/([0-9a-f]{12})/(approve|reject)", self.path)
            if match:
                if DEMO_PUBLIC:
                    return self._json(403, {"error": "Memory review is disabled in the shared demo."})
                candidate_id, action = match.groups()
                reviewer = str(data.get("reviewer", "")).strip()
                if action == "approve":
                    text = str(data.get("text", "")).strip()
                    if len(text) > 2000 or len(reviewer) > 100:
                        raise ValueError("Review text is too long.")
                    result = approve_candidate(CANDIDATES, candidate_id, APPROVED,
                        text=text, valid_until=str(data.get("until", "")), reviewer=reviewer,
                        scope=str(data.get("scope", "snapshot")))
                    return self._json(200, {"status": "approved", "pattern": result["text"]})
                reason = str(data.get("reason", "")).strip()
                if len(reason) > 2000 or len(reviewer) > 100:
                    raise ValueError("Review text is too long.")
                result = reject_candidate(CANDIDATES, candidate_id, reviewer=reviewer, reason=reason)
                return self._json(200, {"status": result["status"]})
            return self._json(404, {"error": "Not found."})
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
            return self._json(400, {"error": str(error)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8767")))
    args = parser.parse_args()
    if DEMO_PUBLIC:
        if not os.environ.get("OPENAI_API_KEY"):
            parser.error("Shared demo requires OPENAI_API_KEY.")
        if not DEMO_OPEN_ACCESS and len(DEMO_PASSWORD) < 16:
            parser.error("Protected demo requires a 16+ character DEMO_ACCESS_PASSWORD.")
        if not os.environ.get("DEMO_STATE_DIR"):
            parser.error("Shared demo requires DEMO_STATE_DIR.")
        if os.environ.get("DEMO_EPHEMERAL_STATE") == "1":
            STATE_DIR.mkdir(parents=True, exist_ok=True)
        elif not STATE_DIR.is_dir():
            parser.error("Shared demo requires an existing persistent DEMO_STATE_DIR.")
        if (DEMO_MAX_RUNS < 1 or not DEMO_CASES or not SNAPSHOTS
                or not all(path.is_file() for path in SNAPSHOTS.values())):
            parser.error("Shared demo requires a positive DEMO_MAX_RUNS and available DEMO_SNAPSHOTS.")
        _quota_used()
    host = "0.0.0.0" if DEMO_PUBLIC else "127.0.0.1"
    server = ThreadingHTTPServer((host, args.port), Handler)
    print(f"Listening on {host}:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
