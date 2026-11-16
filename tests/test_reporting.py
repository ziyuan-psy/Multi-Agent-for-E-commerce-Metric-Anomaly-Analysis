"""Regression tests for scope binding and the sessions-as-money report error."""
from pathlib import Path
import unittest

import yaml

from reporting import bind_headline_values, explanation_errors, render_report, report_facts


class ReportingTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.prediction = {"metric": "revenue", "conclusion": "Traffic grew while conversion remained steady.",
                           "uncertainty": "Campaign details are unavailable.", "hypothesis_check": {"evidence": "The channel evidence supports the increase."}}
        self.trace = [{"tool": "run_sql", "ok": True, "evidence_id": "Q2", "rows": [
            {"traffic_source": "Email", "current_revenue": 200, "comparison_revenue": 100,
             "baseline_revenue": 100, "current_value": 1110, "comparison_value": 1000, "baseline_8p_mean": 1000},
            {"traffic_source": "Search", "current_revenue": 910, "comparison_revenue": 900,
             "baseline_revenue": 900, "current_value": 1110, "comparison_value": 1000, "baseline_8p_mean": 1000}]},
            {"tool": "get_sessions", "ok": True, "evidence_id": "Q3", "rows": [
                {"session_source": "Adwords", "week_start": "2026-10-26", "sessions": 553, "purchase_sessions": 166, "conversion_rate": 166/553},
                {"session_source": "Adwords", "week_start": "2026-11-02", "sessions": 547, "purchase_sessions": 164, "conversion_rate": 164/547}]}]

    def test_headline_is_bound_to_overall_totals_without_changing_raw_model_output(self):
        bound = bind_headline_values(self.prediction, self.trace)
        self.assertEqual(bound["current_period_value"], 1110)
        self.assertEqual(bound["comparison_period_value"], 1000)
        self.assertEqual(bound["baseline_8p_mean"], 1000)
        self.assertNotIn("current_period_value", self.prediction)
        self.prediction["metric"] = "sessions"
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, self.trace)

    def test_missing_or_mixed_scope_headlines_are_rejected(self):
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, self.trace[1:])
        self.trace[0]["rows"][1]["current_value"] = 910
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, self.trace)

    def test_report_distinguishes_search_money_sessions_and_percent_units(self):
        bound = bind_headline_values(self.prediction, self.trace)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        money = next(f for f in facts if f["scope"] == "Channel Search" and f["metric"] == "revenue")
        sessions = next(f for f in facts if f["scope"] == "Channel Search (Adwords)" and f["metric"] == "sessions")
        rate = next(f for f in facts if f["scope"] == "Channel Search (Adwords)" and f["metric"] == "conversion_rate")
        self.assertEqual((money["unit"], money["current"], money["comparison"]), ("money", 910, 900))
        self.assertEqual((sessions["unit"], sessions["current"], sessions["comparison"]), ("sessions", 547, 553))
        self.assertEqual(rate["unit"], "%")
        text = render_report("Why did revenue grow?", "completed", bound, facts, [])
        self.assertIn("| Channel Search | revenue | money | 910.00 | 900.00 |", text)
        self.assertIn("| Channel Search (Adwords) | sessions | sessions | 547 | 553 |", text)
        self.assertIn("| Channel Search (Adwords) | conversion_rate | % | 29.98 | 30.02 |", text)

    def test_old_sessions_as_revenue_prose_is_blocked_from_published_report(self):
        self.prediction["hypothesis_check"]["evidence"] = "Adwords revenue fell from 553 to 547."
        self.assertTrue(explanation_errors(self.prediction))
        bound = bind_headline_values(self.prediction, self.trace)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        text = render_report("Why did revenue grow?", "failed_checks", bound, facts, ["Revise explanation"])
        self.assertNotIn("Adwords revenue fell", text)
        self.assertIn("Explanation requires revision.", text)
