"""Replay the C23 evidence gap without sending gold or calling a model."""
import json
from pathlib import Path
import unittest

from single_agent import output_format
from verifier import (discard_completed_queries, evidence_view, require_revenue_identity,
                      revenue_identity_question, selected_revenue_component,
                      review_message, validate_review)


ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/batch/train_extension_19cbca0_20261118_01/C23_single_agent/C23"


class VerifierContractTest(unittest.TestCase):
    def test_no_anomaly_without_component_claim_does_not_need_decomposition(self):
        draft = {"metric": "revenue", "anomaly_exists": False, "root_cause_type": "no_anomaly",
                 "main_driver": None, "conclusion": "US revenue changed slightly compared with last week.",
                 "hypothesis_check": {"evidence": "Facebook was near its own baseline."}}
        review = {"decision": "revise", "issues": ["Missing get_revenue_decomposition for the main drivers."],
                  "required_queries": ["get_revenue_decomposition"]}
        self.assertEqual(require_revenue_identity(review, "Is Facebook a problem?", draft, [])["decision"], "pass")
        draft["conclusion"] = "A basket-size decline explains the revenue fall."
        self.assertEqual(require_revenue_identity(review, "Is Facebook a problem?", draft, [])["decision"], "revise")

    def test_revenue_price_question_and_cause_schema(self):
        self.assertTrue(revenue_identity_question("Why did revenue fall while orders held up? Did we cut prices?"))
        self.assertTrue(revenue_identity_question("Why is total revenue down when units sold look normal?"))
        strict = output_format(["revenue"], "Did prices fall?", strict_causes=True)
        causes = strict["json_schema"]["schema"]["properties"]["root_cause_type"]["enum"]
        self.assertIn("aov_drop_basket_size", causes)
        self.assertNotIn("units_per_order", causes)
        baseline = output_format(["revenue"], "Did prices fall?")
        self.assertNotIn("enum", baseline["json_schema"]["schema"]["properties"]["root_cause_type"])

    def test_decomposition_direction_is_available_before_headline(self):
        decomposition = {"tool": "get_revenue_decomposition", "ok": True, "rows": [{}],
            "factor_changes": {"orders": -0.004, "units_per_order": -0.129,
                               "avg_unit_price": -0.00005},
            "dominant_component": "units_per_order",
            "period_summary": {"revenue": {"current": 159791, "baseline": 184217}}}
        self.assertEqual(selected_revenue_component(decomposition), "units_per_order")
        review = require_revenue_identity({"decision": "pass", "issues": [], "required_queries": []},
            "Did we cut prices?", {"metric": "revenue", "root_cause_type": "price_drop",
            "main_driver": {"dimension": "revenue_decomposition", "value": "avg_unit_price"}},
            [decomposition])
        self.assertEqual(review["decision"], "revise")
        self.assertIn("units_per_order", " ".join(review["issues"]))

    def test_verifier_rejects_factor_as_cause_type(self):
        decomposition = {"tool": "get_revenue_decomposition", "ok": True, "rows": [{}],
            "factor_changes": {"orders": -0.004, "units_per_order": -0.129,
                               "avg_unit_price": -0.00005},
            "dominant_component": "units_per_order"}
        review = require_revenue_identity({"decision": "pass", "issues": [], "required_queries": []},
            "Did we cut prices?", {"metric": "revenue", "root_cause_type": "units_per_order",
            "main_driver": {"dimension": "revenue_decomposition", "value": "units_per_order"}},
            [decomposition])
        self.assertEqual(review["decision"], "revise")
        self.assertIn("aov_drop_basket_size", " ".join(review["issues"]))

    def test_verifier_rejects_item_count_as_basket_driver_dimension(self):
        decomposition = {"tool": "get_revenue_decomposition", "ok": True, "rows": [{}],
            "factor_changes": {"orders": -0.004, "units_per_order": -0.129,
                               "avg_unit_price": -0.00005},
            "dominant_component": "units_per_order"}
        review = require_revenue_identity({"decision": "pass", "issues": [], "required_queries": []},
            "Did we cut prices?", {"metric": "revenue", "root_cause_type": "aov_drop_basket_size",
            "main_driver": {"dimension": "num_of_item", "value": "units_per_order"}},
            [decomposition])
        self.assertEqual(review["decision"], "revise")
        self.assertIn("revenue_decomposition", " ".join(review["issues"]))

    def test_c23_requires_missing_revenue_decomposition(self):
        result = json.loads((RUN / "result.json").read_text(encoding="utf-8"))
        trace = json.loads((RUN / "queries.json").read_text(encoding="utf-8"))
        review = require_revenue_identity(
            {"decision": "pass", "issues": [], "required_queries": []},
            result["question"], result["model_prediction"], trace)
        self.assertEqual(review["decision"], "revise")
        self.assertIn("get_revenue_decomposition", review["required_queries"])
        self.assertNotIn("get_revenue_decomposition", [q.get("tool") for q in trace])

    def test_verifier_input_excludes_hidden_labels(self):
        result = json.loads((RUN / "result.json").read_text(encoding="utf-8"))
        trace = json.loads((RUN / "queries.json").read_text(encoding="utf-8"))
        payload = json.loads(review_message(result["question"], result["model_prediction"], trace))
        self.assertEqual(set(payload), {"question", "draft", "sql_tool_results"})
        self.assertNotIn("get_schema", [q.get("tool") for q in evidence_view(trace)])
        self.assertNotIn("gold", payload)
        self.assertNotIn("injections_hidden", payload)

    def test_conflicting_pass_is_treated_as_revision(self):
        review = validate_review({"decision": "pass", "issues": ["Check basket size"],
                                  "required_queries": []})
        self.assertEqual(review["decision"], "revise")

    def test_completed_queries_are_not_requested_again(self):
        trace = json.loads((RUN / "queries.json").read_text(encoding="utf-8"))
        review = discard_completed_queries(
            {"decision": "pass", "issues": [], "required_queries": ["get_revenue", "get_revenue_decomposition"]},
            trace)
        self.assertEqual(review["required_queries"], ["get_revenue_decomposition"])

    def test_unavailable_queries_cannot_block_a_pass(self):
        trace = json.loads((RUN / "queries.json").read_text(encoding="utf-8"))
        review = discard_completed_queries(
            {"decision": "pass", "issues": [], "required_queries": ["get_orders"]},
            trace, {"get_revenue", "get_revenue_decomposition", "get_sessions"})
        self.assertEqual(validate_review(review)["decision"], "pass")

    def test_wrong_aov_component_is_rejected_from_sql_factors(self):
        trace = [
            {"tool": "get_revenue", "ok": True,
             "headline_check": {"change_vs_eight_week_mean": -0.13}},
            {"tool": "get_revenue_decomposition", "ok": True, "rows": [{}],
             "factor_changes": {"orders": -0.004, "units_per_order": -0.129,
                                "avg_unit_price": -0.00005}},
        ]
        draft = {"metric": "revenue", "root_cause_type": "aov_drop_basket_size",
                 "main_driver": {"dimension": "revenue_decomposition", "value": "aov"}}
        review = require_revenue_identity(
            {"decision": "pass", "issues": [], "required_queries": []},
            "Revenue fell while orders held up. Did we cut prices?", draft, trace)
        self.assertEqual(review["decision"], "revise")
        self.assertIn("units_per_order", " ".join(review["issues"]))


if __name__ == "__main__":
    unittest.main()
