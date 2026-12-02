"""Target resolution and query requests for representative training questions."""
import unittest
from pathlib import Path

import yaml

from datetime import date, timedelta

from multi_reporting import bind_headline_values, question_target, report_view, session_count_evidence_errors
from multi_investigator import missing_query_actions


class TargetRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))

    def test_metric_and_country_follow_original_population(self):
        examples = (
            ("Total orders dropped this week. Is China the main reason?", "orders", None),
            ("Why did total orders drop compared with last week? Was it caused by lower traffic?", "orders", None),
            ("The US return rate looks high this week. What is causing it?", "return_rate", "United States"),
            ("Customers are waiting longer for their packages this week. Why did delivery time go up?", "avg_delivery_days", None),
            ("More orders were cancelled this week. Is China responsible for the higher cancellation rate?", "cancel_rate", None),
            ("Why did US revenue decline compared with last week? Is something wrong with the Facebook channel?", "revenue", "United States"),
            ("Australia's cancellation rate jumped this week. Does the site-wide cancellation rate show an anomaly?", "cancel_rate", None),
            ("Why did average order value drop in the US this week?", "aov", "United States"),
            ("How many units sold in the US this week?", "units", "United States"),
            ("Why did the Women's return rate rise this week?", "return_rate", None),
        )
        for question, metric, country in examples:
            with self.subTest(question=question):
                self.assertEqual(question_target(question, self.dictionary)["metric"], metric)
                self.assertEqual(question_target(question, self.dictionary)["country"], country)
        self.assertEqual(question_target("Why did the Women's return rate rise this week?", self.dictionary)["department"], "Women")
        self.assertEqual(question_target("Why did the cancellation rate of orders from the Search (Google) channel rise?", self.dictionary)["traffic_source"], "Search")
        self.assertIsNone(question_target("Why did revenue fall? Was the Facebook channel responsible?", self.dictionary)["traffic_source"])

    def test_missing_order_traffic_and_delivery_queries_are_requested(self):
        orders = {"metric": "orders", "anomaly_exists": True}
        self.assertEqual(missing_query_actions(orders, []), ["get_orders()"])
        order_trace = [{"tool": "get_orders", "ok": True, "rows": [{"orders": 1}]}]
        self.assertEqual(missing_query_actions(orders, order_trace), [
            "get_sessions(dimension='session_source')", "get_sessions(dimension='browser')"])
        delivery = {"metric": "avg_delivery_days", "anomaly_exists": True}
        self.assertEqual(missing_query_actions(delivery, []), [
            "get_delivery_times(dimension='overall')", "get_delivery_times(dimension='distribution_center')"])

    def test_new_metric_requires_its_own_headline_tool(self):
        for metric in ("units", "aov", "avg_delivery_days"):
            with self.subTest(metric=metric):
                with self.assertRaisesRegex(ValueError, "headline evidence"):
                    bind_headline_values({"metric": metric}, [])
        with self.assertRaisesRegex(ValueError, "session-count evidence"):
            bind_headline_values({"metric": "sessions"}, [])

    def test_channel_label_is_canonicalized_without_changing_raw_draft(self):
        draft = {"metric": "orders", "root_cause_type": "channel_traffic_drop",
                 "main_driver": {"dimension": "session_source", "value": "Adwords"}}
        query = {"tool": "get_orders", "metric": "orders", "ok": True, "dimension": "overall",
                 "rows": [{"current_value": 80, "comparison_value": 100, "baseline_8p_mean": 100}]}
        bound = bind_headline_values(draft, [query])
        self.assertEqual(bound["main_driver"], {"dimension": "traffic_source", "value": "Search"})
        self.assertEqual(draft["main_driver"], {"dimension": "session_source", "value": "Adwords"})

    def test_session_count_calendar_comparison_uses_queried_population(self):
        root = Path(__file__).resolve().parents[1]
        calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        start = date.fromisoformat(str(calendar["periods"]["baseline"]["start"]))
        rows = [{"week_start": str(start + timedelta(weeks=i)), "sessions": 1000 if i == 7 else 950,
                 "current_value": 950, "comparison_value": 1000, "baseline_8p_mean": 956.25}
                for i in range(9)]
        query = {"tool": "get_session_counts", "metric": "sessions", "ok": True,
                 "evidence_id": "Q1", "scope_country": "China", "dimension": "overall", "rows": rows}
        prediction = {"metric": "sessions", "anomaly_exists": False,
                      "root_cause_type": "no_anomaly_calendar_effect", "main_driver": None}
        question = "Why did traffic from China fall compared with last week?"
        self.assertEqual(session_count_evidence_errors(question, prediction, [query], calendar, self.dictionary), [])
        prediction["root_cause_type"] = "no_anomaly"
        self.assertTrue(session_count_evidence_errors(question, prediction, [query], calendar, self.dictionary))

    def test_no_anomaly_revenue_report_uses_checked_headline(self):
        draft = {"metric": "revenue", "anomaly_exists": False,
                 "conclusion": "Facebook is the primary driver.",
                 "hypothesis_check": {"hypothesis": "", "evidence": "", "verdict": "not_applicable"}}
        trace = [{"tool": "get_revenue", "ok": True,
                  "headline_check": {"anomaly_exists": False}}]
        view = report_view(draft, trace)
        self.assertIn("normal eight-week baseline", view["conclusion"])
        self.assertEqual(draft["conclusion"], "Facebook is the primary driver.")


if __name__ == "__main__":
    unittest.main()
