"""Offline session-grain and Simpson's-paradox regressions; no model or gold."""
import copy
from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb
import yaml

from agent_tools import QueryTools
from reporting import bind_headline_values, check_report, render_report, report_facts
from single_agent import check_prediction, output_format


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name) / "sessions.duckdb"
        root = Path(__file__).resolve().parents[1]
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        self.question = "Why did the site-wide conversion rate drop this week? Did one channel's conversion get worse?"
        self.tools = None

    def tearDown(self):
        if self.tools:
            self.tools.close()
        self.directory.cleanup()

    def fixture(self, mix=True):
        rows = []
        for week in range(9):
            day = str(date(2026, 9, 7) + timedelta(weeks=week))
            current = week == 8
            groups = [("Search", 20, 10), ("Other", 80, 8)] if current and mix else [("Search", 80, 40), ("Other", 20, 2)]
            if current and not mix:
                groups = [("Search", 80, 8), ("Other", 20, 2)]
            for source, count, purchases in groups:
                for i in range(count):
                    session = f"{week}_{source}_{i}"
                    user = i % 2 + 1
                    rows.append((session, day, "home", user, "Chrome", source))
                    if i < purchases:
                        # Two purchase events still count as one purchase session.
                        rows.extend([(session, day, "purchase", user, "Chrome", source)] * 2)
        rows += [("outside", "2026-11-09", "purchase", 1, "Chrome", "Search"),
                 ("before", "2026-09-06 23:59:59", "purchase", 2, "Chrome", "Other")]
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE users AS SELECT * FROM (VALUES (1, 'Brasil'), (2, 'United States')) t(id,country)")
            con.execute("CREATE TABLE events(session_id VARCHAR, created_at TIMESTAMP, event_type VARCHAR, user_id INTEGER, browser VARCHAR, traffic_source VARCHAR)")
            con.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)", rows)
        self.tools = QueryTools(self.path)
        overall = self.tools.get_conversion_rates()
        channels = self.tools.get_conversion_rates("session_source")
        self.assertTrue(overall["ok"], overall)
        self.assertTrue(channels["ok"], channels)
        return overall, channels

    def prediction(self, channels):
        return bind_headline_values({"metric": "conversion_rate", "conclusion": "The observed session composition explains the overall decline.",
            "anomaly_exists": True, "root_cause_type": channels["mechanism"],
            "main_driver": {"dimension": "session_source", "value": channels["dominant_member"]},
            "hypothesis_check": {"hypothesis": "Did one channel's conversion get worse?",
                                 "verdict": "supported" if channels["own_rate_declines"] else "rejected",
                                 "evidence": "Channel rates were checked against their own baseline."},
            "uncertainty": "The operational trigger is not established."}, self.tools.trace)

    def test_global_mix_shift_uses_sessions_not_event_rows_and_preserves_scope(self):
        overall, channels = self.fixture()
        row = overall["rows"][0]
        self.assertEqual(row["current_denominator"], 100)
        self.assertEqual(row["current_numerator"], 18)
        self.assertAlmostEqual(row["current_value"], .18)
        self.assertAlmostEqual(row["baseline_8p_mean"], .42)
        self.assertTrue(overall["headline_check"]["anomaly_exists"])
        self.assertEqual(channels["mechanism"], "mix_shift")
        self.assertEqual(channels["dominant_member"], "Other")
        self.assertEqual(channels["own_rate_declines"], [])
        self.assertAlmostEqual(channels["rate_effect"], 0)
        self.assertAlmostEqual(channels["mix_effect"], -.24)
        self.assertEqual(self.tools.calls, 2)
        self.assertIsNone(channels["scope_country"])
        country = self.tools.get_conversion_rates("overall", "Brasil")
        self.assertEqual(country["rows"][0]["current_denominator"], 50)
        self.assertEqual(country["scope_country"], "Brasil")
        self.assertEqual(country["parameters"], ["Brasil"])
        self.assertFalse(self.tools.get_conversion_rates("browser")["ok"])
        self.assertEqual(self.tools.calls, 4)

    def test_own_rate_decline_is_not_mix_and_wrong_mechanism_or_hypothesis_fails(self):
        _, channels = self.fixture(mix=False)
        self.assertEqual(channels["mechanism"], "funnel_conversion_drop")
        self.assertEqual(channels["dominant_member"], "Search")
        self.assertEqual(channels["own_rate_declines"], ["Search"])
        self.assertAlmostEqual(channels["mix_effect"], 0)
        prediction = self.prediction(channels)
        self.assertEqual(check_prediction(prediction, self.tools.trace), [])
        prediction["root_cause_type"] = "mix_shift"
        prediction["hypothesis_check"]["verdict"] = "rejected"
        errors = check_prediction(prediction, self.tools.trace)
        self.assertTrue(any("root_cause_type" in error for error in errors))
        self.assertTrue(any("hypothesis" in error for error in errors))

    def test_report_units_target_scope_and_count_reconciliation(self):
        _, channels = self.fixture()
        prediction = self.prediction(channels)
        self.assertEqual(check_prediction(prediction, self.tools.trace), [])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        assessment = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(assessment["passed"], assessment["errors"])
        report = render_report(self.question, "completed", prediction, facts, [], assessment["statements"])
        self.assertIn("| Overall question population | conversion_rate | % | 18.00 | 42.00 | 42.00 |", report)
        self.assertIn("| Session source Other | traffic_weight | % | 80.00 | 20.00 | 20.00 |", report)
        self.assertIn("| Session source Other | mix_effect | pp | -19.20 |", report)
        self.assertNotIn("money", report)
        self.assertTrue(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary, report)["passed"])
        self.assertFalse(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary, report.replace("18.00", "19.00"))["passed"])
        trace = copy.deepcopy(self.tools.trace)
        trace[-1]["scope_country"] = "United States"
        self.assertFalse(check_report(self.question, "completed", prediction, trace, self.calendar, self.dictionary)["passed"])
        trace[-1]["rows"][0]["current_denominator"] += 1
        self.assertTrue(any("reconcile" in e for e in check_report(self.question, "completed", prediction, trace, self.calendar, self.dictionary)["errors"]))
        fields = output_format(self.dictionary["metrics"], self.question)["json_schema"]["schema"]["properties"]
        self.assertEqual(fields["metric"]["enum"], ["conversion_rate"])
        with self.assertRaises(ValueError):
            bind_headline_values(prediction, self.tools.trace[1:])


if __name__ == "__main__":
    unittest.main()
