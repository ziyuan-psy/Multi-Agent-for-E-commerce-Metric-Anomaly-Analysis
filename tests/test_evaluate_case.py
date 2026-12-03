"""Offline case-selection and failure-accounting tests using synthetic fixtures."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml

from scripts import evaluate_case as evaluator


class EvaluateCaseTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(dir=evaluator.ROOT)
        self.root = Path(self.directory.name).resolve()
        self.assertTrue(self.root.is_relative_to(evaluator.ROOT.resolve()))
        self.addCleanup(self.directory.cleanup)
        (self.root / "gold/train/cases").mkdir(parents=True)
        self.public = [{"case_id": case_id, "snapshot_id": f"snapshot_{case_id[1:]}", "split": "train",
                        "question": f"Check revenue for {case_id}"} for case_id in ("C07", "C11")]
        (self.root / "gold/train/cases_public.jsonl").write_text(
            "\n".join(json.dumps(row) for row in self.public), encoding="utf-8")
        self.prediction = {"metric": "revenue", "anomaly_exists": False, "current_period_value": 101,
            "comparison_period_value": 100, "baseline_8p_mean": 100, "root_cause_type": "no_anomaly",
            "main_driver": None, "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""},
            "conclusion": "Within the expected range.", "uncertainty": ""}
        for case_id, value in [("C07", 101), ("C11", 104)]:
            gold = {**self.prediction, "current_period_value": value,
                    "expected_values": {"tolerance": {"relative": 0.01}}}
            (self.root / f"gold/train/cases/{case_id}.yaml").write_text(yaml.safe_dump({"gold": gold}), encoding="utf-8")
        self.folder = self.root / "run"
        self.folder.mkdir()
        self.result = {**self.public[0], "status": "completed", "checks": [], "prediction": self.prediction,
            "stats": {"tool_calls": 1, "model_calls": 1, "input_tokens": 10, "output_tokens": 10, "total_tokens": 20, "seconds": 1}}
        self.trace = [{"tool": "run_sql", "query": "SELECT ...", "ok": True,
                       "rows": [{"current_value": 101, "comparison_value": 100, "baseline_8p_mean": 100}]}]
        self.write_run()
        self.root_patch = patch.object(evaluator, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def write_run(self):
        (self.folder / "result.json").write_text(json.dumps(self.result), encoding="utf-8")
        (self.folder / "queries.json").write_text(json.dumps(self.trace), encoding="utf-8")

    def test_selected_case_loads_its_own_gold(self):
        first = evaluator.evaluate_case("C07", self.folder)
        self.assertTrue(first["acceptance_passed"])
        self.assertEqual(first["gold_fields_passed"], 9)
        self.assertEqual(first["split"], "train")
        self.result.update(self.public[1])
        self.write_run()
        second = evaluator.evaluate_case("C11", self.folder)
        self.assertEqual(second["gold_fields_passed"], 8)
        self.assertFalse(second["acceptance_passed"])

    def test_multi_agent_is_rechecked_with_its_own_validator(self):
        self.result["method"] = "multi_agent"
        self.write_run()
        with (patch("scripts.compare_c06_effort.check_multi_prediction", return_value=[]) as multi,
              patch("scripts.compare_c06_effort.check_prediction", side_effect=AssertionError("baseline used"))):
            assessment = evaluator.evaluate_case("C07", self.folder)
        self.assertTrue(assessment["acceptance_passed"])
        multi.assert_called_once()

    def test_wrong_case_snapshot_or_question_cannot_be_scored(self):
        for key in ("case_id", "snapshot_id", "question"):
            with self.subTest(key=key):
                original = self.result[key]
                self.result[key] = "wrong"
                self.write_run()
                with self.assertRaises(ValueError):
                    evaluator.evaluate_case("C07", self.folder)
                self.result[key] = original

    def test_unknown_case_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluator.evaluate_case("C99", self.folder)

    def test_test_split_uses_synthetic_gold_with_unchanged_scoring(self):
        case = {"case_id": "C90", "snapshot_id": "snapshot_90", "split": "test", "question": "Check synthetic revenue"}
        (self.root / "gold/test/cases").mkdir(parents=True)
        (self.root / "gold/test/cases_public.jsonl").write_text(json.dumps(case), encoding="utf-8")
        gold = {**self.prediction, "current_period_value": 104, "expected_values": {"tolerance": {"relative": .01}}}
        (self.root / "gold/test/cases/C90.yaml").write_text(yaml.safe_dump({"gold": gold}), encoding="utf-8")
        self.result.update(case)
        self.write_run()
        assessment = evaluator.evaluate_case("C90", self.folder, split="test")
        self.assertEqual(assessment["split"], "test")
        self.assertEqual(assessment["gold_fields_passed"], 8)
        self.assertFalse(assessment["acceptance_passed"])
        with self.assertRaises(ValueError):
            evaluator.evaluate_case("C90", self.folder)

    def test_legacy_train_run_and_split_mismatch(self):
        self.result.pop("split")
        self.write_run()
        self.assertTrue(evaluator.evaluate_case("C07", self.folder)["acceptance_passed"])
        self.result["split"] = "test"
        self.write_run()
        with self.assertRaises(ValueError):
            evaluator.evaluate_case("C07", self.folder)

    def test_invalid_split_rejected_before_reading_files(self):
        with patch.object(Path, "read_text") as read:
            with self.assertRaises(ValueError):
                evaluator.evaluate_case("C07", self.folder, split="../test")
            read.assert_not_called()

    def test_absolute_relative_and_combined_numeric_tolerances(self):
        path = self.root / "gold/train/cases/C07.yaml"
        for tolerance, expected, score in [({"absolute": .01}, 101.005, 9),
                                           ({"absolute": .01}, 101.02, 8),
                                           ({"relative": .01}, 101.5, 9),
                                           ({"relative": .00001, "absolute": .01}, 101.005, 9)]:
            with self.subTest(tolerance=tolerance, expected=expected):
                gold = {**self.prediction, "current_period_value": expected,
                        "expected_values": {"tolerance": tolerance}}
                path.write_text(yaml.safe_dump({"gold": gold}), encoding="utf-8")
                self.assertEqual(evaluator.evaluate_case("C07", self.folder)["gold_fields_passed"], score)

    def test_failed_run_without_prediction_has_no_accuracy_score(self):
        self.result.update(status="stopped", prediction=None, checks=["HTTP error"])
        self.trace = []
        self.write_run()
        assessment = evaluator.evaluate_case("C07", self.folder)
        self.assertEqual(assessment["runtime_status"], "stopped")
        self.assertIsNone(assessment["gold_fields_passed"])
        self.assertFalse(assessment["acceptance_passed"])

    def test_null_gold_accepts_only_empty_not_applicable_hypothesis(self):
        path = self.root / "gold/train/cases/C07.yaml"
        gold = yaml.safe_load(path.read_text(encoding="utf-8"))
        gold["gold"]["hypothesis_check"] = None
        path.write_text(yaml.safe_dump(gold), encoding="utf-8")
        for verdict, hypothesis, passed in [("not_applicable", "", True),
                ("supported", "An invented cause", False), ("rejected", "An invented cause", False),
                ("not_applicable", "An invented cause", False), (None, "", False)]:
            with self.subTest(verdict=verdict, hypothesis=hypothesis):
                self.prediction["hypothesis_check"] = {"hypothesis": hypothesis, "verdict": verdict, "evidence": ""}
                self.write_run()
                assessment = evaluator.evaluate_case("C07", self.folder)
                check = assessment["gold_checks"][-1]
                self.assertEqual(check["actual"], verdict)
                self.assertIsNone(check["gold"])
                self.assertEqual(check["passed"], passed)
                self.assertEqual(assessment["gold_fields_passed"], 9 if passed else 8)
                self.assertEqual(assessment["acceptance_passed"], passed)

    def test_explicit_gold_hypothesis_still_requires_its_verdict(self):
        path = self.root / "gold/train/cases/C07.yaml"
        gold = yaml.safe_load(path.read_text(encoding="utf-8"))
        gold["gold"]["hypothesis_check"] = {"hypothesis": "Traffic grew", "verdict": "supported"}
        path.write_text(yaml.safe_dump(gold), encoding="utf-8")
        for verdict, hypothesis, passed in [("not_applicable", "", False),
                ("supported", "Traffic grew", True), ("rejected", "Traffic grew", False)]:
            with self.subTest(verdict=verdict):
                self.prediction["hypothesis_check"] = {"hypothesis": hypothesis, "verdict": verdict, "evidence": ""}
                self.write_run()
                assessment = evaluator.evaluate_case("C07", self.folder)
                self.assertEqual(assessment["gold_checks"][-1]["passed"], passed)
                self.assertEqual(assessment["acceptance_passed"], passed)
