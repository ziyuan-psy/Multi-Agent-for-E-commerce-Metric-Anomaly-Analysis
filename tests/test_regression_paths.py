"""Regression checks for report presentation, revenue labels and hypothesis routing."""
import copy
from datetime import date, timedelta
from pathlib import Path
import unittest

import yaml

from reporting import check_report, explanation_errors, named_channel_hypothesis, orders_stable_question, render_report, report_facts, report_view, revenue_evidence_errors
from single_agent import channel_traffic_feedback, check_prediction, missing_query_actions, output_format, revision_tool_mode


class RegressionPathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dictionary = yaml.safe_load((Path(__file__).resolve().parents[1] / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        cls.calendar = yaml.safe_load((Path(__file__).resolve().parents[1] / "config/business_calendar.yaml").read_text(encoding="utf-8"))

    def revenue_report_fixture(self):
        question = "US revenue rose. Did Google search traffic grow?"
        prediction = {"metric": "revenue", "anomaly_exists": True, "root_cause_type": "channel_traffic_spike",
                      "main_driver": {"dimension": "traffic_source", "value": "Email"},
                      "current_period_value": 1100, "comparison_period_value": 1000, "baseline_8p_mean": 1000,
                      "conclusion": "Email is the main driver with the largest contribution.", "uncertainty": "",
                      "hypothesis_check": {"hypothesis": "Did Google search traffic grow?", "verdict": "rejected",
                                           "evidence": "Search has the smallest contribution compared with Email."}}
        channels = [{"traffic_source": name, "current_revenue": current, "comparison_revenue": baseline,
                     "baseline_revenue": baseline, "revenue_delta": current - baseline,
                     "contribution_share": (current - baseline) / 100,
                     "current_value": 1100, "comparison_value": 1000, "baseline_8p_mean": 1000}
                    for name, current, baseline in (("Email", 200, 100), ("Search", 900, 900))]
        sessions = [{"week_start": str(date(2026, 9, 7) + timedelta(weeks=i)), "session_source": source,
                     "sessions": count, "purchase_sessions": count // 5, "conversion_rate": .2}
                    for i in range(9) for source, count in (("Email", 20 if i == 8 else 10), ("Adwords", 100))]
        trace = [{"tool": "get_revenue", "ok": True, "evidence_id": "Q1", "parameters": ["United States"], "rows": channels},
                 {"tool": "get_sessions", "ok": True, "evidence_id": "Q2", "query": "SELECT ... FROM events", "rows": sessions,
                  "period_summary": [{"session_source": source, "sessions_change_vs_baseline": change,
                                      "conversion_rate_change_vs_baseline": 0} for source, change in (("Email", 1), ("Adwords", 0))]}]
        return question, prediction, trace

    def test_revenue_report_separates_driver_and_hypothesis_facts_and_preserves_raw(self):
        question, prediction, trace = self.revenue_report_fixture()
        original = copy.deepcopy(prediction)
        self.assertTrue(explanation_errors(prediction))
        view = report_view(prediction, trace)
        self.assertIn("Email's revenue was above", view["conclusion"])
        self.assertIn("Email's session volume was above", view["conclusion"])
        self.assertIn("Search's session volume remained near", view["hypothesis_check"]["evidence"])
        self.assertNotIn("Email", view["hypothesis_check"]["evidence"])
        self.assertEqual(prediction, original)
        for key in prediction.keys() - {"conclusion", "hypothesis_check"}:
            self.assertEqual(view[key], original[key])
        for key in ("hypothesis", "verdict"):
            self.assertEqual(view["hypothesis_check"][key], original["hypothesis_check"][key])
        self.assertEqual(check_prediction(prediction, trace, question), [])
        checked = check_report(question, "completed", prediction, trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, trace, self.calendar, self.dictionary)
        report = render_report(question, "completed", prediction, facts, [], checked["statements"], trace=trace)
        self.assertNotIn(prediction["conclusion"], report)
        self.assertIn(view["hypothesis_check"]["evidence"], report)
        tampered = report.replace(view["hypothesis_check"]["evidence"], prediction["hypothesis_check"]["evidence"])
        self.assertFalse(check_report(question, "completed", prediction, trace, self.calendar, self.dictionary, tampered)["passed"])

    def test_generated_revenue_prose_cannot_hide_wrong_decisions_or_missing_queries(self):
        question, prediction, trace = self.revenue_report_fixture()
        wrong = copy.deepcopy(prediction)
        wrong["main_driver"]["value"] = "Search"
        self.assertTrue(any("revenue_delta" in e for e in check_prediction(wrong, trace, question)))
        wrong = copy.deepcopy(prediction)
        wrong["hypothesis_check"]["verdict"] = "supported"
        self.assertTrue(any("must be 'rejected'" in e for e in check_prediction(wrong, trace, question)))
        self.assertFalse(check_report(question, "completed", wrong, trace, self.calendar, self.dictionary)["passed"])
        self.assertTrue(check_prediction(prediction, trace[:1], question))
        self.assertFalse(check_report(question, "completed", prediction, trace[:1], self.calendar, self.dictionary)["passed"])

    def test_main_channel_growth_feedback_does_not_use_hypothesis_channel_or_overwrite_json(self):
        question, prediction, trace = self.revenue_report_fixture()
        for row in trace[-1]["period_summary"]:
            row.update(current_sessions=20 if row["session_source"] == "Email" else 100,
                       baseline_sessions=10 if row["session_source"] == "Email" else 100)
        prediction["root_cause_type"] = "channel_traffic_drop"
        original = copy.deepcopy((prediction, trace))
        hint = channel_traffic_feedback(prediction, trace, self.dictionary)
        self.assertIn("Main revenue channel 'Email'", hint)
        self.assertIn("+100.00%", hint)
        self.assertIn("choose root_cause_type='channel_traffic_spike'", hint)
        self.assertIn(hint, check_prediction(prediction, trace, question))
        self.assertNotIn("funnel_conversion_drop", hint)
        self.assertEqual((prediction, trace), original)
        for cause in ("no_anomaly", "mix_shift"):
            draft = {**prediction, "root_cause_type": cause}
            self.assertEqual(channel_traffic_feedback(draft, trace, self.dictionary), hint)
        prediction["root_cause_type"] = "channel_traffic_spike"  # A model can correct its label; the helper did not.
        self.assertEqual(check_prediction(prediction, trace, question), [])

    def test_direction_feedback_handles_decline_mapping_stability_and_missing_evidence(self):
        _, prediction, trace = self.revenue_report_fixture()
        prediction["main_driver"] = {"dimension": "traffic_source", "value": "Search"}
        member = trace[-1]["period_summary"][1]
        member.update(current_sessions=50, baseline_sessions=100)
        original = copy.deepcopy(prediction)
        hint = channel_traffic_feedback(prediction, trace, self.dictionary)
        self.assertIn("session_source='Adwords'", hint)
        self.assertIn("-50.00%", hint)
        self.assertIn("choose root_cause_type='channel_traffic_drop'", hint)
        member["current_sessions"] = 99
        self.assertEqual(channel_traffic_feedback(prediction, trace, self.dictionary), "")
        self.assertEqual(channel_traffic_feedback(prediction, trace[:1], self.dictionary), "")
        member["baseline_sessions"] = 0
        self.assertEqual(channel_traffic_feedback(prediction, trace, self.dictionary), "")
        self.assertEqual(prediction, original)

    def test_return_report_uses_queried_member_without_publishing_raw_calendar_prose(self):
        prediction = {"metric": "return_rate", "conclusion": "A category change rather than a calendar effect.",
                      "root_cause_type": "category_return_spike", "main_driver": {"dimension": "category", "value": "Category A"},
                      "hypothesis_check": {"verdict": "not_applicable", "evidence": ""}}
        trace = [{"tool": "get_return_rates", "ok": True, "dimension": "category",
                  "rows": [{"category": "Category A", "current_value": .12, "baseline_8p_mean": .08}]}]
        original = copy.deepcopy(prediction)
        self.assertTrue(explanation_errors(prediction))
        view = report_view(prediction, trace)
        self.assertEqual(explanation_errors(view), [])
        self.assertIn("Category A's own return rate was above", view["conclusion"])
        self.assertEqual(prediction, original)
        self.assertEqual({**view, "conclusion": original["conclusion"]}, original)
        self.assertIs(report_view(prediction, []), prediction)  # Missing evidence cannot generate a fact.

    def test_browser_report_keeps_decisions_but_replaces_raw_ranking_prose(self):
        prediction = {"metric": "revenue", "conclusion": "The dominant Browser A weakened.",
                      "root_cause_type": "funnel_conversion_drop", "main_driver": {"dimension": "browser", "value": "Browser A"},
                      "hypothesis_check": {"verdict": "rejected", "evidence": "Sessions stayed steady."}}
        trace = [{"tool": "get_sessions", "ok": True, "period_summary": [{"browser": "Browser A",
                  "sessions_change_vs_baseline": -.01, "conversion_rate_change_vs_baseline": -.2}]}]
        original = copy.deepcopy(prediction)
        view = report_view(prediction, trace)
        self.assertTrue(explanation_errors(prediction))
        self.assertEqual(explanation_errors(view), [])
        self.assertIn("session volume remained near", view["conclusion"])
        self.assertIn("conversion rate was below", view["conclusion"])
        self.assertEqual({**view, "conclusion": original["conclusion"]}, original)
        self.assertEqual(prediction, original)

    def test_revenue_schema_cannot_choose_session_dimension_or_rewrite_hypothesis(self):
        question = "US revenue is up. Did Google search traffic grow?"
        fields = output_format(["revenue"], question)["json_schema"]["schema"]["properties"]
        dimensions = fields["main_driver"]["properties"]["dimension"]["enum"]
        self.assertNotIn("session_source", dimensions)
        for dimension in ("traffic_source", "browser", "revenue_decomposition"):
            self.assertIn(dimension, dimensions)
        hypothesis = fields["hypothesis_check"]["properties"]
        self.assertEqual(hypothesis["hypothesis"]["enum"], ["Did Google search traffic grow?"])
        self.assertNotIn("not_applicable", hypothesis["verdict"]["enum"])
        wrong = {"metric": "revenue", "main_driver": {"dimension": "session_source", "value": "Search"}}
        self.assertTrue(any("traffic_source" in e for e in revenue_evidence_errors("", wrong, [], self.dictionary)))

    def test_traffic_loss_browser_query_is_required_before_model_picks_browser_cause(self):
        prediction = {"metric": "revenue", "anomaly_exists": True, "root_cause_type": "mix_shift",
                      "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable"}}
        trace = [{"tool": "get_revenue", "ok": True, "rows": [{"traffic_source": "Email"}]},
                 {"tool": "get_sessions", "ok": True, "rows": [{"session_source": "Email"}]}]
        question = "US revenue fell. Did we lose traffic?"
        required = missing_query_actions(prediction, trace, question)
        self.assertEqual(required, ["get_sessions(country, dimension='browser')"])
        self.assertEqual(revision_tool_mode(required, 3), "ANY")
        trace.append({"tool": "get_sessions", "ok": True, "rows": [{"browser": "Browser A"}]})
        self.assertEqual(missing_query_actions(prediction, trace, question), [])

    def hypothesis_fixture(self, question, verdict):
        prediction = {"metric": "revenue", "anomaly_exists": False, "root_cause_type": "no_anomaly", "main_driver": None,
                      "hypothesis_check": {"hypothesis": question.split(". ")[-1], "verdict": verdict}}
        trace = [{"tool": "get_revenue", "ok": True, "rows": [{"traffic_source": "Email", "current_revenue": 99, "baseline_revenue": 100}]},
                 {"tool": "get_sessions", "ok": True, "rows": [{"session_source": "Email"}],
                  "period_summary": [{"session_source": "Email", "sessions_change_vs_baseline": -.01,
                                      "conversion_rate_change_vs_baseline": -.004}]}]
        return prediction, trace

    def test_named_channel_problem_checks_threshold_even_without_overall_anomaly(self):
        question = "US revenue changed. Is something wrong with Email?"
        prediction, trace = self.hypothesis_fixture(question, "supported")
        self.assertTrue(any("must be 'rejected'" in e for e in revenue_evidence_errors(question, prediction, trace, self.dictionary)))
        prediction["hypothesis_check"]["verdict"] = "rejected"
        self.assertEqual(revenue_evidence_errors(question, prediction, trace, self.dictionary), [])
        trace[-1]["period_summary"][0]["sessions_change_vs_baseline"] = -.2
        prediction["hypothesis_check"]["verdict"] = "supported"
        self.assertEqual(revenue_evidence_errors(question, prediction, trace, self.dictionary), [])
        self.assertEqual(missing_query_actions(prediction, trace[:1], question), ["get_sessions(country, dimension='session_source')"])

    def test_growth_hypothesis_does_not_replace_different_revenue_driver(self):
        question = "US revenue rose. Did Google search traffic grow?"
        prediction, trace = self.hypothesis_fixture(question, "rejected")
        prediction.update(anomaly_exists=True, main_driver={"dimension": "traffic_source", "value": "Email"})
        trace[0]["rows"].append({"traffic_source": "Search", "current_revenue": 100, "baseline_revenue": 100})
        trace[-1]["period_summary"].append({"session_source": "Adwords", "sessions_change_vs_baseline": -.005,
                                           "conversion_rate_change_vs_baseline": 0})
        self.assertEqual(revenue_evidence_errors(question, prediction, trace, self.dictionary), [])
        self.assertEqual(named_channel_hypothesis(question, trace, self.dictionary)["verdict"], "rejected")
        prediction["hypothesis_check"]["hypothesis"] = "Email caused the revenue increase."
        self.assertTrue(any("original hypothesis exactly" in e for e in revenue_evidence_errors(question, prediction, trace, self.dictionary)))

    def test_order_stability_requests_decomposition_before_model_selects_its_dimension(self):
        _, prediction, trace = self.revenue_report_fixture()
        question = "Why did revenue fall even though the order count looks about the same?"
        prediction.update(root_cause_type="mix_shift", main_driver={"dimension": "traffic_source", "value": "Search"},
                          hypothesis_check={"hypothesis": "", "verdict": "not_applicable", "evidence": ""})
        original = copy.deepcopy(prediction)
        self.assertTrue(orders_stable_question(question))
        required = missing_query_actions(prediction, trace, question)
        self.assertEqual(required, ["get_revenue_decomposition(country)"])
        self.assertEqual(revision_tool_mode(required, 3), "ANY")
        self.assertTrue(any("Missing revenue-component" in e for e in check_prediction(prediction, trace, question)))
        self.assertTrue(any("Missing revenue-component" in e for e in check_report(question, "draft", prediction, trace, self.calendar, self.dictionary)["errors"]))
        trace.append({"tool": "get_revenue_decomposition", "ok": True, "rows": [{"orders": 10}]})
        self.assertEqual(missing_query_actions(prediction, trace, question), [])
        self.assertEqual(prediction, original)
        self.assertFalse(orders_stable_question("Why did revenue fall while orders fell and sessions stayed stable?"))
        self.assertNotIn("get_revenue_decomposition(country)", missing_query_actions(prediction, trace[:-1], "Why did revenue fall?"))

    def test_google_alias_and_decline_hypothesis_generate_own_channel_facts(self):
        _, prediction, trace = self.revenue_report_fixture()
        question = "US revenue rose. Was it caused by a drop in the Google channel?"
        prediction["hypothesis_check"]["hypothesis"] = question.split(". ")[-1]
        original = copy.deepcopy(prediction)
        expected = named_channel_hypothesis(question, trace, self.dictionary)
        self.assertEqual((expected["channel"], expected["verdict"]), ("Search", "rejected"))
        view = report_view(prediction, trace)
        self.assertIn("Search's revenue remained near", view["hypothesis_check"]["evidence"])
        self.assertNotIn("Email", view["hypothesis_check"]["evidence"])
        self.assertEqual(check_prediction(prediction, trace, question), [])
        self.assertEqual(prediction, original)
        trace[0]["rows"][1]["current_revenue"] = 600
        self.assertEqual(named_channel_hypothesis(question, trace, self.dictionary)["verdict"], "supported")
        traffic_question = "Did Google traffic decline?"
        self.assertEqual(named_channel_hypothesis(traffic_question, trace, self.dictionary)["verdict"], "rejected")
        trace[-1]["period_summary"][1]["sessions_change_vs_baseline"] = -.2
        self.assertEqual(named_channel_hypothesis(traffic_question, trace, self.dictionary)["verdict"], "supported")

    def test_hypothesis_facts_do_not_require_an_anomaly_driver_or_override_verdict(self):
        question = "US revenue changed. Is something wrong with Email?"
        prediction, trace = self.hypothesis_fixture(question, "rejected")
        prediction.update(conclusion="Overall revenue remained near its baseline.", uncertainty="")
        prediction["hypothesis_check"]["evidence"] = "Email's contribution dominates all channels."
        original = copy.deepcopy(prediction)
        view = report_view(prediction, trace)
        self.assertIn("Email's session volume remained near", view["hypothesis_check"]["evidence"])
        self.assertEqual(explanation_errors(view), [])
        self.assertIsNone(view["main_driver"])
        self.assertFalse(view["anomaly_exists"])
        self.assertEqual(view["root_cause_type"], "no_anomaly")
        for key in ("hypothesis", "verdict"):
            self.assertEqual(view["hypothesis_check"][key], original["hypothesis_check"][key])
        self.assertEqual(prediction, original)
        prediction["hypothesis_check"]["verdict"] = "supported"
        self.assertEqual(report_view(prediction, trace)["hypothesis_check"]["verdict"], "supported")
        self.assertTrue(any("must be 'rejected'" in e for e in revenue_evidence_errors(question, prediction, trace, self.dictionary)))
        self.assertEqual(report_view(prediction, trace[:1])["hypothesis_check"]["evidence"], prediction["hypothesis_check"]["evidence"])


if __name__ == "__main__":
    unittest.main()
