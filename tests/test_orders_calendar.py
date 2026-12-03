"""Order-count scope, eight-week baselines and calendar acceptance; no model/gold."""
import copy
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb
import yaml

from agent_tools import QueryTools
from reporting import bind_headline_values, calendar_context, check_report, render_report, report_facts, report_view
from single_agent import check_prediction, missing_query_actions, revision_tool_mode


class OrdersCalendarTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.tools = None
        root = Path(__file__).resolve().parents[1]
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        self.question = "Why did China's order count fall so much compared with last week?"

    def tearDown(self):
        if self.tools:
            self.tools.close()
        self.directory.cleanup()

    def fixture(self, zero_week=False):
        path = Path(self.directory.name) / "orders.duckdb"
        rows = []
        for week in range(9):
            stamp = datetime(2026, 9, 7) + timedelta(weeks=week)
            count = 0 if zero_week and week == 2 else 108 if week == 7 else 100
            for user, complete, cancelled in [(1, count, 10), (2, 20, 4)]:
                for index in range(complete + cancelled):
                    created = datetime(2026, 11, 8, 23, 59, 59) if week == 8 and user == 1 and index == 99 else stamp
                    status = "Cancelled" if index >= complete else "Returned" if index == 0 else "Complete"
                    rows.append((len(rows), user, status, created))
        rows += [(9001, 1, "Complete", datetime(2026, 9, 6, 23, 59, 59)),
                 (9002, 1, "Complete", datetime(2026, 11, 9))]
        with duckdb.connect(str(path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE users AS SELECT * FROM (VALUES (1, 'China'), (2, 'Elsewhere')) t(id, country)")
            con.execute("CREATE TABLE orders(order_id INTEGER, user_id INTEGER, status VARCHAR, created_at TIMESTAMP)")
            con.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", rows)
            con.execute("CREATE TABLE order_items AS SELECT order_id FROM orders CROSS JOIN range(3)")
        self.tools = QueryTools(path)
        result = self.tools.get_orders("China")
        self.assertTrue(result["ok"], result)
        return result

    def prediction(self):
        return bind_headline_values({"metric": "orders", "anomaly_exists": False,
            "root_cause_type": "no_anomaly_calendar_effect", "main_driver": None,
            "conclusion": "A calendar pre-sale effect explains the comparison.", "uncertainty": "",
            "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}, self.tools.trace)

    def test_orders_grain_non_cancelled_scope_and_period_boundaries(self):
        result = self.fixture()
        self.assertEqual(len(result["rows"]), 9)
        self.assertEqual(result["parameters"], ["China"])
        self.assertEqual(result["scope_country"], "China")
        self.assertIn(self.dictionary["metrics"]["orders"]["numerator"], result["query"])
        self.assertNotIn("order_items", result["query"])
        for row in result["rows"]:
            self.assertEqual(row["current_value"], 100)
            self.assertEqual(row["comparison_value"], 108)
            self.assertEqual(row["baseline_8p_mean"], 101)
        self.assertFalse(result["headline_check"]["anomaly_exists"])
        site = self.tools.get_orders()
        self.assertEqual(site["rows"][0]["current_value"], 120)
        self.assertEqual(site["rows"][0]["baseline_8p_mean"], 121)
        self.assertIsNone(site["scope_country"])
        self.assertEqual(site["parameters"], [])

    def test_zero_order_week_is_included_in_eight_week_mean(self):
        result = self.fixture(zero_week=True)
        self.assertEqual(result["rows"][2]["orders"], 0)
        self.assertEqual(result["rows"][0]["baseline_8p_mean"], 88.5)
        self.assertTrue(result["headline_check"]["anomaly_exists"])

    def test_missing_orders_query_allows_tools_and_sessions_do_not_replace_it(self):
        draft = {"metric": "orders", "anomaly_exists": True}
        sessions = [{"tool": "get_sessions", "ok": True, "rows": [{"sessions": 100}]}]
        self.assertEqual(missing_query_actions(draft, sessions, self.question), ["get_orders()"])
        self.assertEqual(revision_tool_mode(["get_orders()"], 2), "ANY")
        with self.assertRaisesRegex(ValueError, "get_orders"):
            bind_headline_values(draft, sessions)
        self.fixture()
        self.assertEqual(missing_query_actions(draft, self.tools.trace, self.question),
                         ["get_sessions(dimension='session_source')", "get_sessions(dimension='browser')"])
        self.assertEqual(revision_tool_mode(missing_query_actions(draft, self.tools.trace, self.question), 1), "ANY")

    def test_baseline_anomaly_and_calendar_country_and_comparison_time(self):
        self.fixture()
        prediction = self.prediction()
        self.assertEqual(check_prediction(prediction, self.tools.trace, self.question), [])
        wrong = {**prediction, "anomaly_exists": True}
        self.assertTrue(any("eight-week baseline" in e for e in check_prediction(wrong, self.tools.trace, self.question)))
        wrong = {**prediction, "root_cause_type": "no_anomaly"}
        self.assertTrue(any("no_anomaly_calendar_effect" in e for e in check_prediction(wrong, self.tools.trace, self.question)))
        context = calendar_context(self.tools.trace, self.calendar, "orders")
        self.assertEqual(context["country"], "China")
        self.assertIn("comparison_period", context["matched_events"][0]["overlapping_periods"])
        self.assertNotIn("current_period", context["matched_events"][0]["overlapping_periods"])
        for change in ("country", "current", "baseline", "future"):
            calendar = copy.deepcopy(self.calendar)
            event = calendar["events"][0]
            if change == "country":
                event["scope"]["country"] = "Elsewhere"
            else:
                start, end = {"current": ("2026-11-02", "2026-11-08"), "baseline": ("2026-09-07", "2026-09-13"), "future": ("2026-11-09", "2026-11-15")}[change]
                event.update(start=start, end=end)
            checked = check_report(self.question, "completed", prediction, self.tools.trace, calendar, self.dictionary)
            self.assertFalse(checked["passed"], change)
            plain = {**prediction, "root_cause_type": "no_anomaly"}
            self.assertTrue(check_report(self.question, "completed", plain, self.tools.trace, calendar, self.dictionary)["passed"])
        trace = copy.deepcopy(self.tools.trace)
        trace[-1]["scope_country"] = None
        self.assertFalse(check_report(self.question, "completed", prediction, trace, self.calendar, self.dictionary)["passed"])
        trace = copy.deepcopy(self.tools.trace)
        trace[-1]["rows"].pop()
        self.assertTrue(check_prediction(prediction, trace, self.question))

    def test_report_count_facts_calendar_context_and_raw_audit(self):
        self.fixture()
        prediction = self.prediction()
        original = copy.deepcopy(prediction)
        view = report_view(prediction, self.tools.trace)
        self.assertIn("China's non-cancelled order count was within", view["conclusion"])
        self.assertIn("below the comparison week", view["conclusion"])
        self.assertEqual(prediction, original)
        self.assertEqual({**view, "conclusion": original["conclusion"]}, original)
        checked = check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertEqual(facts[0]["unit"], "count")
        report = render_report(self.question, "completed", prediction, facts, [], checked["statements"], trace=self.tools.trace)
        self.assertIn(view["conclusion"], report)
        self.assertIn("China Double-11 pre-sale", report)
        self.assertNotIn(original["conclusion"], report)
        tampered = report.replace(view["conclusion"], original["conclusion"])
        self.assertFalse(check_report(self.question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary, tampered)["passed"])


if __name__ == "__main__":
    unittest.main()
