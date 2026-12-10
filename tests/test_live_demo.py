"""Public demo access and durable model-run budget."""
import base64
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
from threading import Thread
from threading import Event
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import ui_server


class LiveDemoTest(unittest.TestCase):
    def test_followups_share_budget_and_case_and_survive_reload(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshots = {name: root / f"snap{name[1:]}.duckdb" for name in ("C23", "C32")}
            for path in snapshots.values():
                path.touch()
            finished = Event()
            launches = []
            facts = json.loads((ui_server.ROOT / "runs/C23/check_20261128_144212/report_facts.json").read_text())

            def fake_launch(thread_id, run_id, question, case, prior, tools, models, tokens):
                launches.append((case, tools, models, bool(prior)))
                path = ui_server.RUNS / run_id
                ui_server._write_json(path / "result.json", {"status": "completed", "question": question,
                    "stats": {"tool_calls": 4 if len(launches) == 1 else 2,
                              "model_calls": 6, "total_tokens": 1000},
                    "prediction": {"metric": "revenue"}})
                ui_server._write_json(path / "report_facts.json", facts if len(launches) == 1 else [])
                with ui_server._lock:
                    state = ui_server._read_json(ui_server._thread_file(thread_id))
                    state["tool_calls"] += 4 if len(launches) == 1 else 2
                    state["model_calls"] += 6
                    state["total_tokens"] += 1000
                    state["turns"][-1]["status"] = "completed"
                    state["status"] = "completed"
                    ui_server._write_json(ui_server._thread_file(thread_id), state)
                    ui_server._active = None
                finished.set()

            with (patch.object(ui_server, "DEMO_PUBLIC", True),
                  patch.object(ui_server, "DEMO_PASSWORD", "test-password-long-enough"),
                  patch.object(ui_server, "DEMO_MAX_RUNS", 3),
                  patch.object(ui_server, "SNAPSHOTS", snapshots),
                  patch.object(ui_server, "RUNS", root / "runs"),
                  patch.object(ui_server, "THREADS", root / "threads"),
                  patch.object(ui_server, "QUOTA_DB", root / "quota.sqlite3"),
                  patch.object(ui_server, "_launch_thread", fake_launch)):
                server = ThreadingHTTPServer(("127.0.0.1", 0), ui_server.Handler)
                worker = Thread(target=server.serve_forever, daemon=True)
                worker.start()
                base = f"http://127.0.0.1:{server.server_port}"
                auth = "Basic " + base64.b64encode(b"demo:test-password-long-enough").decode()
                headers = {"Authorization": auth, "Origin": base, "Content-Type": "application/json"}

                def post(path, question, snapshot="C23"):
                    body = json.dumps({"question": question, "snapshot": snapshot}).encode()
                    return json.load(urlopen(Request(base + path, data=body, headers=headers, method="POST")))

                try:
                    first = post("/api/threads", "Why did revenue drop?")
                    self.assertTrue(finished.wait(2)); finished.clear()
                    thread_id = first["id"]
                    path = "/api/threads/" + thread_id + "/messages"
                    cached = post(path, "How much did basket size change?")
                    self.assertIn("[T1:Q3]", cached["turns"][-1]["answer"])
                    self.assertEqual(cached["tool_calls"], 4)
                    self.assertEqual(ui_server._quota_used(), 1)
                    self.assertEqual(post(path, "What about 2025?")["status"], "unsupported")
                    with self.assertRaises(HTTPError) as changed:
                        post(path, "Why did delivery time rise?", "C32")
                    self.assertEqual(changed.exception.code, 409)
                    second = post(path, "Which country contributed most?")
                    self.assertTrue(finished.wait(2))
                    self.assertEqual(launches, [("C23", 15, 24, False), ("C23", 11, 18, True)])
                    with urlopen(Request(base + "/api/threads/" + thread_id,
                                         headers={"Authorization": auth})) as response:
                        restored = json.load(response)
                    self.assertEqual(restored["tool_calls"], 6)
                    self.assertEqual(restored["remaining_tool_calls"], 9)
                    self.assertEqual(restored["remaining_turns"], 0)
                    self.assertEqual(ui_server._quota_used(), 2)
                    with self.assertRaises(HTTPError) as fourth:
                        post(path, "And what else?")
                    self.assertEqual(fourth.exception.code, 409)
                finally:
                    server.shutdown(); server.server_close(); worker.join(timeout=3)

    def test_quota_survives_reopening_and_stops_at_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            quota = Path(directory) / "quota.sqlite3"
            with patch.object(ui_server, "QUOTA_DB", quota), patch.object(ui_server, "DEMO_MAX_RUNS", 2):
                self.assertEqual(ui_server._quota_used(), 0)
                self.assertTrue(ui_server._reserve_demo_run())
                self.assertEqual(ui_server._quota_used(), 1)
                self.assertTrue(ui_server._reserve_demo_run())
                self.assertFalse(ui_server._reserve_demo_run())
                self.assertEqual(ui_server._quota_used(), 2)

    def test_recorded_cases_are_password_protected_without_spending_quota(self):
        with tempfile.TemporaryDirectory() as directory:
            quota = Path(directory) / "quota.sqlite3"
            with (patch.object(ui_server, "DEMO_PUBLIC", True),
                  patch.object(ui_server, "DEMO_PASSWORD", "test-password-long-enough"),
                  patch.object(ui_server, "STATIC", ui_server.ROOT / "ui_preview" / "hybrid"),
                  patch.object(ui_server, "QUOTA_DB", quota)):
                server = ThreadingHTTPServer(("127.0.0.1", 0), ui_server.Handler)
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                base = f"http://127.0.0.1:{server.server_port}"
                auth = "Basic " + base64.b64encode(b"demo:test-password-long-enough").decode()
                try:
                    with self.assertRaises(HTTPError) as unauthorized:
                        urlopen(base + "/saved.json")
                    self.assertEqual(unauthorized.exception.code, 401)
                    request = Request(base + "/saved.json", headers={"Authorization": auth})
                    with urlopen(request) as response:
                        archive = json.load(response)
                    self.assertEqual(set(archive["runs"]), {"C01", "C23", "C32"})
                    self.assertEqual(ui_server._quota_used(), 0)
                    memory = Request(base + "/api/memory", headers={"Authorization": auth})
                    with self.assertRaises(HTTPError) as blocked:
                        urlopen(memory)
                    self.assertEqual(blocked.exception.code, 403)
                finally:
                    server.shutdown()
                    server.server_close()
                    thread.join(timeout=3)

    def test_open_demo_loads_without_credentials_and_keeps_memory_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            with (patch.object(ui_server, "DEMO_PUBLIC", True),
                  patch.object(ui_server, "DEMO_OPEN_ACCESS", True),
                  patch.object(ui_server, "DEMO_PASSWORD", ""),
                  patch.object(ui_server, "STATIC", ui_server.ROOT / "ui_preview" / "hybrid"),
                  patch.object(ui_server, "QUOTA_DB", Path(directory) / "quota.sqlite3")):
                server = ThreadingHTTPServer(("127.0.0.1", 0), ui_server.Handler)
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                base = f"http://127.0.0.1:{server.server_port}"
                try:
                    with urlopen(base + "/") as response:
                        self.assertEqual(response.status, 200)
                    with urlopen(base + "/saved.json") as response:
                        self.assertEqual(set(json.load(response)["runs"]), {"C01", "C23", "C32"})
                    with self.assertRaises(HTTPError) as blocked:
                        urlopen(base + "/api/memory")
                    self.assertEqual(blocked.exception.code, 403)
                    self.assertEqual(ui_server._quota_used(), 0)
                finally:
                    server.shutdown(); server.server_close(); thread.join(timeout=3)

    def test_one_live_submission_uses_quota_and_next_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = root / "snap23.duckdb"
            snapshot.touch()
            finished = Event()

            def fake_launch(thread_id, run_id, question, case, prior, tools, models, tokens):
                path = ui_server.RUNS / run_id
                ui_server._write_json(path / "result.json", {"status": "completed", "question": question,
                    "stats": {"tool_calls": 3, "model_calls": 4, "total_tokens": 1000},
                    "prediction": {"metric": "revenue"}})
                with ui_server._lock:
                    state = ui_server._read_json(ui_server._thread_file(thread_id))
                    state["tool_calls"] = 3
                    state["model_calls"] = 4
                    state["total_tokens"] = 1000
                    state["turns"][-1]["status"] = "completed"
                    state["status"] = "completed"
                    ui_server._write_json(ui_server._thread_file(thread_id), state)
                    ui_server._active = None
                finished.set()

            with (patch.object(ui_server, "DEMO_PUBLIC", True),
                  patch.object(ui_server, "DEMO_PASSWORD", "test-password-long-enough"),
                  patch.object(ui_server, "DEMO_MAX_RUNS", 1),
                  patch.object(ui_server, "SNAPSHOTS", {"C23": snapshot}),
                  patch.object(ui_server, "RUNS", root / "runs"),
                  patch.object(ui_server, "THREADS", root / "threads"),
                  patch.object(ui_server, "QUOTA_DB", root / "quota.sqlite3"),
                  patch.object(ui_server, "_launch_thread", fake_launch)):
                server = ThreadingHTTPServer(("127.0.0.1", 0), ui_server.Handler)
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                base = f"http://127.0.0.1:{server.server_port}"
                auth = "Basic " + base64.b64encode(b"demo:test-password-long-enough").decode()
                body = json.dumps({"question": "Why did revenue drop this week?", "snapshot": "C23"}).encode()
                headers = {"Authorization": auth, "Origin": base, "Content-Type": "application/json"}
                try:
                    request = Request(base + "/api/threads", data=body, headers=headers, method="POST")
                    with urlopen(request) as response:
                        self.assertEqual(response.status, 202)
                        thread_id = json.load(response)["id"]
                    self.assertTrue(finished.wait(2))
                    with urlopen(Request(base + "/api/threads/" + thread_id, headers={"Authorization": auth})) as response:
                        self.assertEqual(json.load(response)["remaining_tool_calls"], 12)
                    self.assertEqual(ui_server._quota_used(), 1)
                    with self.assertRaises(HTTPError) as exhausted:
                        urlopen(Request(base + "/api/threads", data=body, headers=headers, method="POST"))
                    self.assertEqual(exhausted.exception.code, 429)
                    self.assertEqual(ui_server._quota_used(), 1)
                finally:
                    server.shutdown()
                    server.server_close()
                    thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
