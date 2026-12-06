"""Multi-turn boundaries and checked-evidence reuse, without model calls."""
import json
from pathlib import Path
import unittest

from live_threads import answer_from_facts, classify
from live_followup import COUNTRY_SQL
from multi_agent_tools import QueryTools
from ui_server import ROOT


class LiveThreadsTest(unittest.TestCase):
    def test_first_question_and_boundaries(self):
        self.assertEqual(classify("Why did revenue drop?", ROOT)[0], "ok")
        self.assertEqual(classify("Why did revenue and returns fall?", ROOT)[0], "clarify")
        self.assertEqual(classify("Tell me a joke", ROOT)[0], "unsupported")
        self.assertEqual(classify("What happened in 2025?", ROOT)[0], "unsupported")
        self.assertEqual(classify("DELETE FROM orders", ROOT)[0], "rejected")

    def test_followup_scope_and_ambiguous_reference(self):
        self.assertEqual(classify("How much did basket size change?", ROOT, "revenue")[0], "ok")
        self.assertEqual(classify("Which country contributed most?", ROOT, "revenue")[0], "ok")
        self.assertEqual(classify("How much did it drop?", ROOT, "revenue")[0], "clarify")
        self.assertEqual(classify("Why did shipping time increase?", ROOT, "revenue")[0], "new_thread")

    def test_c23_checked_fact_answers_without_new_query(self):
        path = ROOT / "runs/C23/fed266a1/report_facts.json"
        if not path.is_file():
            self.skipTest("Local C23 training trace not present")
        facts = json.loads(path.read_text(encoding="utf-8"))
        answer = answer_from_facts("How much did basket size change?", {"status": "completed", "facts": facts})
        self.assertIn("12.9% decrease", answer)
        self.assertIn("[Q3]", answer)
        self.assertIsNone(answer_from_facts("Which country contributed most?", {"status": "completed", "facts": facts}))
        self.assertIsNone(answer_from_facts("How much did basket size change?", {"status": "failed_checks", "facts": facts}))

    def test_country_query_reconciles_to_checked_c23_total(self):
        snapshot = ROOT / "snap23.duckdb"
        prior = ROOT / "runs/C23/check_20261128_144212/report_facts.json"
        if not snapshot.is_file() or not prior.is_file():
            self.skipTest("Local C23 training snapshot not present")
        tools = QueryTools(snapshot)
        try:
            query = tools.run_sql(COUNTRY_SQL)
            self.assertTrue(query["ok"])
            rows = query["rows"]
            headline = next(x for x in json.loads(prior.read_text(encoding="utf-8"))
                            if x.get("scope") == "Overall question population" and x.get("metric") == "revenue")
            self.assertAlmostEqual(sum(x["current_revenue"] for x in rows), headline["current"], places=2)
            self.assertAlmostEqual(sum(x["baseline_revenue"] for x in rows), headline["baseline"], places=2)
            self.assertEqual(min(rows, key=lambda x: x["revenue_delta"])["country"], "China")
            self.assertEqual(tools.calls, 1)
        finally:
            tools.con.close()

    def test_named_country_reuses_checked_country_fact(self):
        run = {"status": "completed", "facts": [{"scope": "Country China", "metric": "revenue",
            "current": 53546.28, "baseline": 62682.32, "evidence_id": "T2:Q1"}]}
        self.assertIn("[T2:Q1]", answer_from_facts("What about China?", run))
        self.assertIsNone(answer_from_facts("Why was China lower?", run))


if __name__ == "__main__":
    unittest.main()
