"""Offline orchestration regressions: failures continue, without retries or API use."""
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from scripts import run_batch as batch


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(dir=batch.ROOT)
        self.addCleanup(self.directory.cleanup)
        self.output = Path(self.directory.name) / "batch"

    @staticmethod
    def process(command, **kwargs):
        case = command[command.index("--case") + 1]
        folder = Path(command[command.index("--output") + 1])
        kwargs["stdout"].write(f"Synthetic {case} log\n")
        result = {"status": "failed_checks" if case == "C01" else "completed", "checks": [],
                  "stats": {"tool_calls": 2, "model_calls": 1, "input_tokens": 10, "output_tokens": 5,
                            "total_tokens": 15, "seconds": 2, "usage_available": True}}
        (folder / "result.json").write_text(json.dumps(result), encoding="utf-8")
        (folder / "requests.jsonl").write_text('\n'.join(json.dumps(r) for r in
            [{"event": "request_start"}, {"event": "request_end", "outcome": "response"}]), encoding="utf-8")
        return SimpleNamespace(returncode=1 if case == "C01" else 0)

    @staticmethod
    def gold(case, folder):
        return {"gold_fields_passed": 6 if case == "C01" else 9, "gold_fields_total": 9,
                "acceptance_passed": case != "C01"}

    def test_failed_and_missing_results_continue_once_in_order_with_unknown_cost(self):
        def process(command, **kwargs):
            if "C06" in command:
                raise OSError("Synthetic startup failure")
            return self.process(command, **kwargs)

        with patch.object(batch.subprocess, "run", side_effect=process) as runner, \
                patch.object(batch, "evaluate_case", side_effect=self.gold) as gold, \
                patch.object(batch, "evaluate_report", return_value={"passed": True}) as report:
            summary = batch.run_batch(["C01", "C06", "C07"], self.output)
        self.assertEqual([c.args[0][c.args[0].index("--case") + 1] for c in runner.call_args_list], ["C01", "C06", "C07"])
        self.assertEqual((gold.call_count, report.call_count), (2, 2))
        self.assertEqual(summary["fully_passed"], 1)
        self.assertEqual(summary["totals"]["total_tokens"], 30)
        self.assertEqual(summary["usage_may_be_incomplete_cases"], ["C06"])
        rows = summary["rows"]
        self.assertEqual(rows[0]["runtime_status"], "failed_checks")
        self.assertEqual(rows[0]["gold_fields_passed"], 6)
        self.assertIsNone(rows[1]["runtime_status"])
        self.assertIsNone(rows[1]["gold_fields_passed"])
        self.assertIsNone(rows[1]["total_tokens"])
        self.assertTrue(rows[2]["passed"])
        for case in ["C01", "C06", "C07"]:
            self.assertTrue((self.output / case / "batch_case.json").is_file())
            self.assertTrue((self.output / case / "console.log").is_file())
        self.assertEqual(json.loads((self.output / "summary.json").read_text(encoding="utf-8"))["finished"], 3)

    def test_gold_exception_does_not_skip_report_or_next_case(self):
        with patch.object(batch.subprocess, "run", side_effect=self.process) as runner, \
                patch.object(batch, "evaluate_case", side_effect=[ValueError("Synthetic scoring failure"), self.gold("C07", None)]), \
                patch.object(batch, "evaluate_report", side_effect=[{"passed": True}, {"passed": False}]) as report:
            summary = batch.run_batch(["C06", "C07"], self.output)
        self.assertEqual((runner.call_count, report.call_count), (2, 2))
        self.assertEqual(summary["fully_passed"], 0)
        self.assertTrue(summary["rows"][0]["report_passed"])
        self.assertEqual(summary["rows"][0]["errors"][0]["stage"], "gold")
        self.assertEqual(summary["rows"][1]["gold_fields_passed"], 9)
        self.assertFalse(summary["rows"][1]["passed"])

    def test_duplicates_and_existing_output_cannot_launch_or_overwrite(self):
        with patch.object(batch.subprocess, "run") as runner:
            with self.assertRaises(ValueError):
                batch.run_batch(["C01", "C01"], self.output)
            self.output.mkdir()
            marker = self.output / "original.txt"
            marker.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                batch.run_batch(["C01"], self.output)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
            runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
