"""Offline session-grain and Simpson's-paradox regressions; no model or gold."""
import copy
from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb
import yaml

from multi_agent_tools import QueryTools
from multi_reporting import bind_headline_values, check_report, conversion_evidence_errors, explanation_errors, render_report, report_facts, report_view
from multi_investigator import check_prediction, conversion_model_result, missing_query_actions, output_format, revision_tool_mode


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
        return bind_headline_values({"metric": "conversion_rate", "conclusion": "Source conversion rates were checked against their own baselines.",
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
        self.assertTrue(self.tools.get_conversion_rates("browser")["ok"])
        self.assertEqual(self.tools.calls, 4)

    def test_own_rate_decline_is_not_mix_and_wrong_mechanism_or_hypothesis_fails(self):
        _, channels = self.fixture(mix=False)
        self.assertEqual(channels["mechanism"], "funnel_conversion_drop")
        self.assertEqual(channels["dominant_member"], "Search")
        self.assertEqual(channels["own_rate_declines"], ["Search"])
        self.assertAlmostEqual(channels["mix_effect"], 0)
        self.assertTrue(self.tools.get_conversion_rates("browser")["ok"])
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
        report = render_report(self.question, "completed", prediction, facts, [], assessment["statements"], trace=self.tools.trace)
        self.assertIn("| Overall question population | conversion_rate | % | 18.00 | 42.00 | 42.00 |", report)
        self.assertIn("| Session source Other | traffic_weight | % | 80.00 | 20.00 | 20.00 |", report)
        self.assertIn("| Session source Other | purchase_session_share | % | 44.44 | 4.76 | 4.76 |", report)
        self.assertIn("source sessions / all sessions", report)
        self.assertIn("source purchase sessions / all purchase sessions", report)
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

    def test_conversion_prose_cannot_substitute_purchase_share_for_session_weight(self):
        prediction = {"metric": "conversion_rate", "conclusion": "The source's share of total conversions caused the decline.",
                      "hypothesis_check": {"evidence": "Its own conversion rate remained stable."}, "uncertainty": ""}
        self.assertTrue(any("different denominators" in error for error in explanation_errors(prediction)))
        prediction["conclusion"] = "The source's own conversion rate remained stable."
        self.assertEqual(explanation_errors(prediction), [])
        prediction["hypothesis_check"]["evidence"] = "Traffic proportions were mistaken for conversion proportions."
        self.assertTrue(explanation_errors(prediction))

    def test_wording_error_with_evidence_in_text_cannot_request_more_queries(self):
        _, channels = self.fixture()
        prediction = self.prediction(channels)
        prediction["conclusion"] = "The channel's share of total conversions explains the decline."
        errors = explanation_errors(prediction)  # Audit the unpublished model wording.
        self.assertTrue(errors)
        self.assertTrue(any("evidence" in error for error in errors))  # The old keyword trigger.
        required = missing_query_actions(prediction, self.tools.trace)
        self.assertEqual(required, [])
        self.assertEqual(revision_tool_mode(required, self.tools.calls), "NONE")
        # Mixed wording/missing-data errors still request the actually absent view.
        incomplete = self.tools.trace[:1]
        self.assertTrue(check_prediction(prediction, incomplete))
        required = missing_query_actions(prediction, incomplete)
        self.assertEqual(required, ["get_conversion_rates(dimension='session_source')"])
        self.assertEqual(revision_tool_mode(required, 1), "ANY")

    def test_session_share_wording_checks_queried_source_and_direction(self):
        _, channels = self.fixture()
        prediction = self.prediction(channels)
        prediction["conclusion"] = "Other's share of sessions increased while its own conversion rate remained stable."
        self.assertEqual(check_prediction(prediction, self.tools.trace), [])
        checked = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        prediction["conclusion"] = "Other's share of session traffic rose."
        self.assertEqual(check_prediction(prediction, self.tools.trace), [])
        for text in ["Other's share of sessions decreased.", "Search's share of sessions increased.",
                     "Other's share of sessions did not increase.", "Search's session traffic weight remained stable."]:
            with self.subTest(text=text):
                prediction["conclusion"] = text
                self.assertTrue(any("Session share direction" in e for e in conversion_evidence_errors(prediction, self.tools.trace)))
                self.assertTrue(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)["passed"])
        for text in ["Other's traffic weight means its share of total conversions.", "Other's share grew."]:
            prediction["conclusion"] = text
            self.assertTrue(explanation_errors(prediction))

    def test_model_candidate_and_feedback_use_literal_source_without_weakening_rank_guard(self):
        _, channels = self.fixture()
        visible = conversion_model_result(channels)
        self.assertEqual(visible["driver_candidate"], "Other")
        self.assertNotIn("dominant_member", visible)
        self.assertEqual(channels["dominant_member"], "Other")
        self.assertEqual(self.tools.trace[-1]["dominant_member"], "Other")
        self.assertEqual(visible["rows"], channels["rows"])
        prediction = self.prediction(channels)
        prediction["conclusion"] = "The dominant channel increased its share of sessions."
        errors = explanation_errors(prediction)
        self.assertTrue(any("concrete name 'Other'" in e for e in errors))
        self.assertTrue(check_report(self.question, "draft", prediction, self.tools.trace, self.calendar, self.dictionary)["passed"])
        self.assertEqual(revision_tool_mode(missing_query_actions(prediction, self.tools.trace), 2), "NONE")
        prediction["conclusion"] = "Other increased its share of sessions while its own conversion rate stayed stable."
        self.assertEqual(check_prediction(prediction, self.tools.trace), [])
        checked = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        self.assertTrue(any("largest same-direction" in statement for statement in checked["statements"]))

    def test_code_report_facts_preserve_raw_text_and_structured_decisions(self):
        _, channels = self.fixture()
        prediction = self.prediction(channels)
        prediction["conclusion"] = "Other is the dominant channel and the main driver."
        prediction["hypothesis_check"]["evidence"] = "The dominant channel has a bigger share of conversions."
        original = copy.deepcopy(prediction)
        view = report_view(prediction, self.tools.trace)
        self.assertEqual(prediction, original)
        for key in ("metric", "anomaly_exists", "root_cause_type", "main_driver", "current_period_value", "comparison_period_value", "baseline_8p_mean"):
            self.assertEqual(view[key], prediction[key])
        for key in ("hypothesis", "verdict"):
            self.assertEqual(view["hypothesis_check"][key], prediction["hypothesis_check"][key])
        self.assertIn("Other's own conversion rate remained near", view["conclusion"])
        self.assertIn("Other increased its share of sessions", view["conclusion"])
        self.assertTrue(explanation_errors(prediction))
        self.assertEqual(explanation_errors(view), [])
        self.assertEqual(check_prediction(prediction, self.tools.trace), [])
        checked = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        report = render_report(self.question, "completed", prediction, facts, [], checked["statements"], trace=self.tools.trace)
        self.assertNotIn(prediction["conclusion"], report)
        self.assertIn(view["conclusion"], report)
        self.assertFalse(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary,
                                     report.replace(view["conclusion"], prediction["conclusion"]))["passed"])
        for key, value in [("root_cause_type", "price_drop"), ("main_driver", {"dimension": "session_source", "value": "Search"})]:
            bad = copy.deepcopy(prediction)
            bad[key] = value
            self.assertTrue(check_prediction(bad, self.tools.trace))
        bad = copy.deepcopy(prediction)
        bad["hypothesis_check"]["verdict"] = "supported"
        self.assertTrue(check_prediction(bad, self.tools.trace))


if __name__ == "__main__":
    unittest.main()
