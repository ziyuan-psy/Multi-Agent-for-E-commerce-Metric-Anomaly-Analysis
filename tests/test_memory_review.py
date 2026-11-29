"""A model conclusion cannot enter prompt memory without a human review action."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from investigation_support import approved_memory, memory_context
from memory_review import (approve_candidate, create_candidate, list_candidates,
                           load_candidate, reject_candidate)


class MemoryReviewTest(unittest.TestCase):
    def _candidate(self, directory):
        return create_candidate(directory, case_id="C23", snapshot_id="snapshot_23",
            question="Why did revenue fall?", target={"metric": "revenue", "country": None},
            prediction={"conclusion": "Case-specific basket-size conclusion",
                        "root_cause_type": "aov_drop_basket_size"},
            trace=[{"ok": True, "evidence_id": "Q2"}, {"ok": False, "evidence_id": "Q3"}],
            source_run=Path("runs/C23/example"), as_of_date="2026-11-09")

    def test_candidate_needs_human_text_approval_and_is_scoped(self):
        with TemporaryDirectory() as folder:
            directory = Path(folder) / "candidates"
            approved_path = Path(folder) / "approved.yaml"
            candidate = self._candidate(directory)
            self.assertEqual(list_candidates(directory)[0]["status"], "pending")
            self.assertEqual(approved_memory(approved_path, snapshot_id="snapshot_23",
                metric="revenue", country=None, as_of_date="2026-11-09"), [])
            with self.assertRaises(ValueError):
                approve_candidate(directory, candidate["id"], approved_path, text="",
                                  valid_until="2026-12-01", reviewer="analyst")
            with self.assertRaises(ValueError):
                approve_candidate(directory, candidate["id"], approved_path, text="Review seasonality",
                                  valid_until="2026-01-01", reviewer="analyst")
            approve_candidate(directory, candidate["id"], approved_path,
                text="Check basket size and unit price separately before attributing a revenue decline.",
                valid_until="2026-12-01", reviewer="analyst", scope="snapshot")
            self.assertEqual(load_candidate(directory, candidate["id"])["status"], "approved")
            self.assertEqual(approved_memory(approved_path, snapshot_id="snapshot_23",
                metric="revenue", country=None, as_of_date="2026-11-09"),
                ["Check basket size and unit price separately before attributing a revenue decline."])
            self.assertEqual(approved_memory(approved_path, snapshot_id="snapshot_46",
                metric="revenue", country=None, as_of_date="2026-11-09"), [])
            self.assertEqual(memory_context(approved_path, split="test", snapshot_id="snapshot_23",
                metric="revenue", country=None, as_of_date="2026-11-09"), [])
            with self.assertRaises(ValueError):
                approve_candidate(directory, candidate["id"], approved_path, text="duplicate",
                                  valid_until="2026-12-01", reviewer="analyst")

    def test_rejection_never_changes_approved_file(self):
        with TemporaryDirectory() as folder:
            directory = Path(folder) / "candidates"
            approved_path = Path(folder) / "approved.yaml"
            candidate = self._candidate(directory)
            reject_candidate(directory, candidate["id"], reviewer="analyst",
                             reason="Case-specific and unsupported as a general rule")
            self.assertEqual(load_candidate(directory, candidate["id"])["status"], "rejected")
            self.assertFalse(approved_path.exists())
            with self.assertRaises(ValueError):
                approve_candidate(directory, candidate["id"], approved_path, text="bad",
                                  valid_until="2026-12-01", reviewer="analyst")

    def test_candidate_id_cannot_escape_queue(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                load_candidate(Path(folder), "../../approved.yaml")


if __name__ == "__main__":
    unittest.main()
