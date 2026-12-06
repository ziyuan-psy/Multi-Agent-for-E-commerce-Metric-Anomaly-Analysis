"""The local review API applies a real approval without touching project memory."""
import json
from http.server import ThreadingHTTPServer
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen

import yaml

import ui_server


class UiServerTest(unittest.TestCase):
    def test_approval_endpoint_writes_only_isolated_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            candidates = root / "candidates"
            candidates.mkdir()
            approved = root / "approved.yaml"
            candidate_id = "abcdef123456"
            record = {"id": candidate_id, "status": "pending", "case_id": "C27",
                      "snapshot_id": "snap27", "as_of_date": "2026-11-08",
                      "question": "Why did revenue drop?", "metric": "revenue",
                      "country": None, "evidence_ids": ["Q2"]}
            (candidates / f"{candidate_id}.json").write_text(json.dumps(record), encoding="utf-8")
            with patch.object(ui_server, "CANDIDATES", candidates), patch.object(ui_server, "APPROVED", approved):
                server = ThreadingHTTPServer(("127.0.0.1", 0), ui_server.Handler)
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    base = f"http://127.0.0.1:{server.server_port}"
                    with urlopen(base + "/api/memory/" + candidate_id) as response:
                        detail = json.load(response)
                    self.assertNotIn("source_run", detail)
                    body = json.dumps({"reviewer": "Test reviewer", "text": "Check unit price by category.",
                                       "until": "2026-12-31", "scope": "snapshot"}).encode()
                    request = Request(base + "/api/memory/" + candidate_id + "/approve",
                                      data=body, headers={"Content-Type": "application/json"}, method="POST")
                    with urlopen(request) as response:
                        self.assertEqual(json.load(response)["status"], "approved")
                    self.assertEqual(yaml.safe_load(approved.read_text(encoding="utf-8"))
                                     ["patterns"][0]["snapshot_id"], "snap27")
                finally:
                    server.shutdown()
                    server.server_close()
                    thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
