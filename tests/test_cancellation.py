"""Order-grain cancellation queries, routing and report checks; no gold/API calls."""
import copy
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb
import yaml

from multi_agent_tools import QueryTools
from multi_reporting import bind_headline_values, check_report, render_report, report_facts, report_view
from multi_investigator import check_prediction, missing_query_actions, revision_tool_mode


class CancellationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        path = Path(self.directory.name) / "cancellation.duckdb"
        rows = []
        for week in range(9):
            stamp = datetime(2026, 9, 7) + timedelta(weeks=week)
            groups = [(1, 10, 5), (2, 10, 1)] if week == 8 else [(1, 30, 9), (2, 10, 1)] if week == 7 else [(1, 10, 1), (2, 10, 1)]
            for user, count, cancelled in groups:
                for i in range(count):
                    created = datetime(2026, 11, 8, 23, 59, 59) if week == 8 and user == 1 and i == 9 else stamp
                    rows.append((len(rows), user, "Cancelled" if i < cancelled else "Complete", created))
        rows.extend([(9001, 1, "Cancelled", datetime(2026, 9, 6, 23, 59, 59)),
                     (9002, 1, "Cancelled", datetime(2026, 11, 9))])
        items = [(order, status) for order, _, status, _ in rows for _ in range(8 if status == "Cancelled" else 1)]
        with duckdb.connect(str(path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE users AS SELECT * FROM (VALUES (1, 'Country A', 'Search'), (2, 'Country B', 'Facebook')) t(id, country, traffic_source)")
            con.execute("CREATE TABLE orders(order_id INTEGER, user_id INTEGER, status VARCHAR, created_at TIMESTAMP)")
            con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", rows)
            con.execute("CREATE TABLE order_items(order_id INTEGER, status VARCHAR)")
            con.executemany("INSERT INTO order_items VALUES (?, ?)", items)
        self.tools = QueryTools(path)
        root = Path(__file__).resolve().parents[1]
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        self.question = "Why did the order cancellation rate rise this week?"

    def tearDown(self):
        self.tools.close()
        self.directory.cleanup()

    def views(self):
        overall = self.tools.get_cancel_rates()
        countries = self.tools.get_cancel_rates("country")
        self.assertTrue(overall["ok"], overall)
        self.assertTrue(countries["ok"], countries)
        return overall, countries

    def prediction(self):
        return bind_headline_values({"metric": "cancel_rate", "anomaly_exists": True,
            "root_cause_type": "country_cancel_spike", "main_driver": {"dimension": "country", "value": "Country A"},
            "conclusion": "The dominant country has the largest contribution.", "uncertainty": "",
            "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}, self.tools.trace)

    def test_orders_grain_all_orders_denominator_boundaries_and_eight_weekly_rates(self):
        overall, countries = self.views()
        row = overall["rows"][0]
        self.assertEqual(row["current_numerator"], 6)
        self.assertEqual(row["current_denominator"], 20)
        self.assertEqual(row["current_value"], .3)
        self.assertEqual(row["comparison_value"], .25)
        self.assertAlmostEqual(row["baseline_8p_mean"], .11875)
        self.assertNotAlmostEqual(row["baseline_8p_mean"], row["baseline_numerator"] / row["baseline_denominator"])
        self.assertEqual(row["baseline_observed_weeks"], 8)
        self.assertIsNone(overall["scope_country"])
        self.assertEqual(overall["parameters"], [])
        self.assertNotIn("order_items", overall["query"])
        self.assertIn(self.dictionary["metrics"]["cancel_rate"]["numerator"], overall["query"])
        self.assertEqual(countries["dominant_member"], "Country A")
        country = self.tools.get_cancel_rates(country="Country A")
        self.assertTrue(country["ok"], country)
        self.assertEqual(country["rows"][0]["current_value"], .5)
        self.assertEqual(country["parameters"], ["Country A"])
        self.assertFalse(self.tools.get_cancel_rates("category")["ok"])
        self.assertEqual(self.tools.calls, 4)

    def test_channel_scope_is_applied_to_headline_and_country_breakdown(self):
        overall = self.tools.get_cancel_rates(traffic_source="Search")
        countries = self.tools.get_cancel_rates("country", traffic_source="Search")
        self.assertTrue(overall["ok"] and countries["ok"])
        self.assertEqual(overall["scope_traffic_source"], "Search")
        self.assertEqual(countries["scope_traffic_source"], "Search")
        self.assertEqual(overall["rows"][0]["current_denominator"], 10)
        self.assertEqual(overall["rows"][0]["current_numerator"], 5)
        self.assertEqual(overall["rows"][0]["current_value"], .5)
        self.assertEqual([row["country"] for row in countries["rows"]], ["Country A"])
        self.assertEqual(countries["parameters"], ["Search"])

    def test_missing_cancel_evidence_requires_queries_even_for_no_anomaly_draft(self):
        draft = {"metric": "cancel_rate", "anomaly_exists": False}
        expected = ["get_cancel_rates(dimension='overall')", "get_cancel_rates(dimension='country')"]
        self.assertEqual(missing_query_actions(draft, [], self.question), expected)
        self.assertEqual(revision_tool_mode(expected, 2), "ANY")
        self.tools.get_cancel_rates()
        self.assertEqual(missing_query_actions(draft, self.tools.trace, self.question), expected[1:])
        self.tools.get_cancel_rates("country")
        self.assertEqual(missing_query_actions(draft, self.tools.trace, self.question), [])
        self.assertEqual(revision_tool_mode([], 2), "NONE")
        self.assertEqual(self.prediction()["current_period_value"], .3)
        with self.assertRaisesRegex(ValueError, "get_cancel_rates"):
            bind_headline_values(self.prediction(), self.tools.trace[1:])

    def test_wrong_country_cause_scope_counts_and_baseline_coverage_are_rejected(self):
        self.views()
        prediction = self.prediction()
        self.assertEqual(check_prediction(prediction, self.tools.trace, self.question), [])
        wrong = {**prediction, "main_driver": {"dimension": "country", "value": "Country B"}}
        self.assertTrue(any("observed country" in e for e in check_prediction(wrong, self.tools.trace, self.question)))
        wrong = {**prediction, "root_cause_type": "mix_shift"}
        self.assertTrue(any("country_cancel_spike" in e for e in check_prediction(wrong, self.tools.trace, self.question)))
        for problem in ("scope", "counts", "coverage"):
            trace = copy.deepcopy(self.tools.trace)
            if problem == "scope":
                trace[-1]["scope_country"] = "Country A"
            elif problem == "counts":
                trace[-1]["rows"][0]["current_numerator"] += 1
            else:
                trace[-1]["rows"][0]["baseline_observed_weeks"] = 7
            self.assertTrue(check_prediction(prediction, trace, self.question))
            self.assertFalse(check_report(self.question, "completed", prediction, trace, self.calendar, self.dictionary)["passed"])

    def test_country_report_percentage_counts_and_raw_audit_remain_consistent(self):
        self.views()
        prediction = self.prediction()
        original = copy.deepcopy(prediction)
        view = report_view(prediction, self.tools.trace)
        self.assertIn("Country A's own order cancellation rate was above", view["conclusion"])
        self.assertEqual(prediction, original)
        self.assertEqual({**view, "conclusion": original["conclusion"]}, original)
        checked = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(all(fact["unit"] == "%" for fact in facts if fact["metric"] == "cancel_rate"))
        self.assertTrue(all(fact["unit"] == "count" for fact in facts if fact["metric"] in ("cancelled_orders", "all_orders")))
        report = render_report(self.question, "completed", prediction, facts, [], checked["statements"], trace=self.tools.trace)
        self.assertIn(view["conclusion"], report)
        self.assertNotIn(original["conclusion"], report)
        tampered = report.replace(view["conclusion"], original["conclusion"])
        self.assertFalse(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary, tampered)["passed"])


if __name__ == "__main__":
    unittest.main()
