"""Deterministic baseline tests: synthetic inputs, no model or gold answers."""
from datetime import date, timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import duckdb
import yaml

from agent_tools import BudgetExceeded, QueryTools
import sql_playbook as playbook


class PlaybookRulesTests(unittest.TestCase):
    def setUp(self):
        self.revenue = {"rows": [{"traffic_source": "Search", "current_value": 80,
                                 "baseline_8p_mean": 100, "revenue_delta": -20}]}
        self.mapping = {"period_summary": [{"session_source": "Adwords", "sessions_change_vs_baseline": -.2}]}
        self.factors = {"factor_changes": {"orders": -.2, "units_per_order": 0, "avg_unit_price": 0}}

    def test_revenue_factors_and_category_members_come_from_query_values(self):
        for component, expected in (("units_per_order", "aov_drop_basket_size"), ("avg_unit_price", "price_drop")):
            decomposition = {"factor_changes": {"orders": .01, "units_per_order": 0, "avg_unit_price": 0}}
            decomposition["factor_changes"][component] = -.25
            cause, driver = playbook.revenue_cause(self.revenue, decomposition, self.mapping,
                                                   {"period_summary": []}, None, .05)
            self.assertEqual(cause, expected)
            self.assertEqual(driver, {"dimension": "revenue_decomposition", "value": component})
        categories = {"rows": [{"category": "Synthetic category", "revenue_delta": -30},
                               {"category": "Other category", "revenue_delta": 10}]}
        _, driver = playbook.revenue_cause(self.revenue, decomposition, self.mapping,
                                           {"period_summary": []}, categories, .05)
        self.assertEqual(driver, {"dimension": "category", "value": "Synthetic category"})

    def test_traffic_direction_and_browser_conversion_are_evidence_driven(self):
        for change, cause in ((-.2, "channel_traffic_drop"), (.2, "channel_traffic_spike")):
            self.mapping["period_summary"][0]["sessions_change_vs_baseline"] = change
            got, driver = playbook.revenue_cause(self.revenue, self.factors, self.mapping,
                                                {"period_summary": []}, None, .05)
            self.assertEqual(got, cause)
            self.assertEqual(driver, {"dimension": "traffic_source", "value": "Search"})
        browsers = {"period_summary": [{"browser": "Synthetic browser", "sessions_change_vs_baseline": .01,
                     "conversion_rate_change_vs_baseline": -.4, "current_sessions": 100,
                     "baseline_conversion_rate": .5, "current_conversion_rate": .3}]}
        cause, driver = playbook.revenue_cause(self.revenue, self.factors, self.mapping, browsers, None, .05)
        self.assertEqual((cause, driver["value"]), ("funnel_conversion_drop", "Synthetic browser"))

    def test_unknown_mechanism_is_not_forced_into_traffic(self):
        self.mapping["period_summary"][0]["sessions_change_vs_baseline"] = .01
        with self.assertRaises(ValueError):
            playbook.revenue_cause(self.revenue, self.factors, self.mapping, {"period_summary": []}, None, .05)


class PlaybookBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.database = self.root / "sample.duckdb"
        with duckdb.connect(str(self.database)) as con:
            con.execute("CREATE TABLE users AS SELECT 1 AS id, 'United States' AS country")
            con.execute("CREATE TABLE orders(order_id INTEGER, user_id INTEGER, status VARCHAR, created_at TIMESTAMP)")
            con.executemany("INSERT INTO orders VALUES (?, 1, 'Complete', ?)",
                            [(i, date(2026, 9, 7) + timedelta(weeks=i)) for i in range(9)])
        self.dictionary = yaml.safe_load((playbook.ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.calendar = yaml.safe_load((playbook.ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))

    def test_complete_orders_run_needs_no_credentials_model_or_gold(self):
        public = self.root / "gold/train"
        public.mkdir(parents=True)
        case = {"case_id": "C90", "snapshot_id": "synthetic", "split": "train", "question": "Why did total orders change this week?"}
        (public / "cases_public.jsonl").write_text(json.dumps(case), encoding="utf-8")
        (self.root / "config").mkdir()
        for name, data in (("metric_dictionary", self.dictionary), ("business_calendar", self.calendar)):
            (self.root / f"config/{name}.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        folder = self.root / "run"
        with patch.object(playbook, "ROOT", self.root), patch("single_agent.dotenv_values", side_effect=AssertionError("No credentials")):
            self.assertEqual(playbook.investigate("C90", self.database, folder), 0)
        result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["prediction"]["root_cause_type"], "no_anomaly")
        self.assertEqual(result["stats"]["tool_calls"], 3)
        self.assertTrue(all(result["stats"][key] == 0 for key in ("model_calls", "input_tokens", "output_tokens", "total_tokens")))
        self.assertEqual((folder / "requests.jsonl").read_text(encoding="utf-8"), "")
        self.assertTrue(result["report_consistency_passed"])
        self.assertTrue((folder / "report.md").read_text(encoding="utf-8").startswith("# Fixed SQL playbook"))

    def test_shared_fifteen_call_budget_cannot_be_bypassed(self):
        import time
        tools = QueryTools(self.database)
        self.addCleanup(tools.close)
        for _ in range(15):
            tools.get_schema()
        with self.assertRaises(BudgetExceeded):
            playbook.solve("Why did total orders change this week?", tools, self.dictionary, self.calendar, time.perf_counter())
        self.assertEqual(tools.calls, 15)


if __name__ == "__main__":
    unittest.main()
