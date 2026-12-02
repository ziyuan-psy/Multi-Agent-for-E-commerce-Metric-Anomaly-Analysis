"""Target resolution and query requests for representative training questions."""
import unittest
from pathlib import Path

import yaml

from reporting import bind_headline_values, question_target, report_view
from single_agent import missing_query_actions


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
