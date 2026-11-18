"""Shipping-day grain, weekly baselines, query routing and report regressions; no gold/API."""
import copy
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb
import yaml

from agent_tools import QueryTools
from reporting import bind_headline_values, check_report, render_report, report_facts, report_view
from single_agent import check_prediction, missing_query_actions, revision_tool_mode


class ShippingTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        path = Path(self.directory.name) / "shipping.duckdb"
        rows = []
        for week in range(9):
            start = datetime(2026, 9, 7) + timedelta(weeks=week)
            count, days = (2, 3.25) if week == 8 else (3, 2.25) if week == 7 else (1, 1.25)
            for index in range(count):
                created = datetime(2026, 11, 8, 23, 59, 59) if week == 8 and index == 1 else start
                rows.append((week, 1, 1, created, created + timedelta(days=days), "Returned"))
            rows.extend([(week, 2, 2, start, start + timedelta(days=.5), "Complete")] * 2)
            rows.append((week, 1, 1, start, None, "Cancelled"))
        for created in (datetime(2026, 9, 6, 23, 59, 59), datetime(2026, 11, 9)):
            rows.append((999, 1, 1, created, created + timedelta(days=99), "Complete"))
        with duckdb.connect(str(path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE users AS SELECT * FROM (VALUES (1, 'Brasil'), (2, 'Elsewhere')) t(id, country)")
            con.execute("CREATE TABLE products AS SELECT * FROM (VALUES (1, 1), (2, 2)) t(id, distribution_center_id)")
            con.execute("CREATE TABLE distribution_centers AS SELECT * FROM (VALUES (1, 'North Depot'), (2, 'South Depot')) t(id, name)")
            con.execute("CREATE TABLE orders AS SELECT 1 AS order_id, TIMESTAMP '2030-01-01' AS shipped_at")
            con.execute("CREATE TABLE order_items(order_id INTEGER, user_id INTEGER, product_id INTEGER, created_at TIMESTAMP, shipped_at TIMESTAMP, status VARCHAR)")
            con.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?, ?)", rows)
        self.tools = QueryTools(path)
        root = Path(__file__).resolve().parents[1]
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        self.question = "Why did the average order shipping time increase this week?"

    def tearDown(self):
        self.tools.close()
        self.directory.cleanup()

    def views(self):
        overall = self.tools.get_shipping_times()
        centers = self.tools.get_shipping_times("distribution_center")
        self.assertTrue(overall["ok"], overall)
        self.assertTrue(centers["ok"], centers)
        return overall, centers

    def prediction(self):
        return bind_headline_values({"metric": "avg_ship_days", "anomaly_exists": True,
            "root_cause_type": "fulfillment_delay_dc", "main_driver": {"dimension": "distribution_center", "value": "North Depot"},
            "conclusion": "The dominant center has the largest impact.", "uncertainty": "",
            "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}, self.tools.trace)

    def test_item_seconds_fixed_boundaries_all_countries_and_mean_of_weekly_means(self):
        overall, centers = self.views()
        row = overall["rows"][0]
        self.assertEqual(row["current_value"], 1.875)
        self.assertAlmostEqual(row["comparison_value"], 1.55)
        self.assertAlmostEqual(row["baseline_8p_mean"], .85)
        self.assertNotAlmostEqual(row["baseline_8p_mean"], row["baseline_numerator"] / row["baseline_denominator"])
        self.assertEqual(row["current_denominator"], 4)
        self.assertEqual(row["baseline_observed_weeks"], 8)
        self.assertIsNone(overall["scope_country"])
        self.assertEqual(overall["parameters"], [])
        self.assertIn(self.dictionary["metrics"]["avg_ship_days"]["numerator"], overall["query"])
        self.assertNotIn("orders o", overall["query"])
        self.assertEqual(centers["dominant_member"], "North Depot")
        member = next(row for row in centers["rows"] if row["distribution_center"] == "North Depot")
        self.assertEqual(member["current_value"], 3.25)
        self.assertEqual(member["baseline_8p_mean"], 1.375)
        country = self.tools.get_shipping_times(country="Brazil")
        self.assertTrue(country["ok"], country)
        self.assertEqual(country["rows"][0]["current_value"], 3.25)
        self.assertEqual(country["parameters"], ["Brasil"])
        rejected = self.tools.get_shipping_times("country")
        self.assertFalse(rejected["ok"])
        self.assertEqual(self.tools.calls, 4)

    def test_missing_views_allow_queries_but_field_or_prose_revisions_do_not(self):
        draft = {"metric": "avg_ship_days"}
        expected = ["get_shipping_times(dimension='overall')", "get_shipping_times(dimension='distribution_center')"]
        self.assertEqual(missing_query_actions(draft, [], self.question), expected)
        self.assertEqual(revision_tool_mode(expected, 0), "ANY")
        self.tools.get_shipping_times()
        self.assertEqual(missing_query_actions(draft, self.tools.trace, self.question), expected[1:])
        self.tools.get_shipping_times("distribution_center")
        self.assertEqual(missing_query_actions(draft, self.tools.trace, self.question), [])
        self.assertEqual(revision_tool_mode([], 2), "NONE")
        prediction = self.prediction()
        self.assertEqual(prediction["current_period_value"], 1.875)
        with self.assertRaisesRegex(ValueError, "get_shipping_times"):
            bind_headline_values(prediction, self.tools.trace[1:])

    def test_wrong_center_cause_scope_counts_or_baseline_coverage_are_rejected(self):
        self.views()
        prediction = self.prediction()
        self.assertEqual(check_prediction(prediction, self.tools.trace, self.question), [])
        for driver in ("Unknown", "South Depot"):
            wrong = {**prediction, "main_driver": {"dimension": "distribution_center", "value": driver}}
            self.assertTrue(any("observed name" in e for e in check_prediction(wrong, self.tools.trace, self.question)))
        wrong = {**prediction, "root_cause_type": "mix_shift"}
        self.assertTrue(any("fulfillment_delay_dc" in e for e in check_prediction(wrong, self.tools.trace, self.question)))
        for problem in ("scope", "counts", "coverage"):
            trace = copy.deepcopy(self.tools.trace)
            if problem == "scope":
                trace[-1]["scope_country"] = "Brasil"
            elif problem == "counts":
                trace[-1]["rows"][0]["current_denominator"] += 1
            else:
                trace[-1]["rows"][0]["baseline_observed_weeks"] = 7
            self.assertTrue(check_prediction(prediction, trace, self.question))
            self.assertFalse(check_report(self.question, "completed", prediction, trace, self.calendar, self.dictionary)["passed"])

    def test_report_days_item_counts_named_center_and_raw_audit_are_consistent(self):
        self.views()
        prediction = self.prediction()
        original = copy.deepcopy(prediction)
        view = report_view(prediction, self.tools.trace)
        self.assertIn("North Depot's own average shipping time was above", view["conclusion"])
        self.assertEqual(prediction, original)
        self.assertEqual({**view, "conclusion": original["conclusion"]}, original)
        checked = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(all(fact["unit"] == "days" for fact in facts if fact["metric"] == "avg_ship_days"))
        self.assertTrue(all(fact["unit"] == "count" for fact in facts if fact["metric"] == "shipped_items"))
        report = render_report(self.question, "completed", prediction, facts, [], checked["statements"], trace=self.tools.trace)
        self.assertIn(view["conclusion"], report)
        self.assertNotIn(original["conclusion"], report)
        tampered = report.replace(view["conclusion"], original["conclusion"])
        self.assertFalse(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary, tampered)["passed"])


if __name__ == "__main__":
    unittest.main()
