"""Focused checks for memory isolation, handoff, and bounded SQL recovery."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import duckdb

from agent_tools import QueryTools
from investigation_support import (approved_memory, clarification_issue, clarify_in_terminal, memory_context,
                                   handoff_report, investigation_state)
from reporting import render_report, render_summary_chart


class InvestigationSupportTest(unittest.TestCase):
    def test_unapproved_and_stale_patterns_cannot_enter_context(self):
        with TemporaryDirectory() as folder:
            memory = Path(folder) / "approved.yaml"
            memory.write_text("""patterns:
  - text: stale conclusion
    approved: true
    snapshot_id: snapshot_old
  - text: expired holiday
    approved: true
    valid_until: 2026-01-01
  - text: pending model guess
    approved: false
  - text: scoped stable pattern
    approved: true
    snapshot_id: snapshot_23
    metric: revenue
""", encoding="utf-8")
            self.assertEqual(approved_memory(memory, snapshot_id="snapshot_23", metric="revenue",
                country=None, as_of_date="2026-11-09"), ["scoped stable pattern"])
            self.assertEqual(approved_memory(memory, snapshot_id="snapshot_46", metric="revenue",
                country=None, as_of_date="2026-11-09"), [])
            self.assertEqual(memory_context(memory, split="test", snapshot_id="snapshot_23",
                metric="revenue", country=None, as_of_date="2026-11-09"), [])

    def test_ambiguous_manual_question_requests_clarification(self):
        self.assertIn("KPI", clarification_issue("Why did it drop?", {"metric": None}, "2026-11-08"))
        self.assertIn("2026-11-08", clarification_issue("Revenue fell last month", {
            "metric": "revenue"}, "2026-11-08"))
        self.assertIsNotNone(clarification_issue("Revenue fell in 2026-W40", {
            "metric": "revenue"}, "2026-11-08"))
        dictionary = {"glossary": {"countries": {"aliases": {
            "US / United States": "United States", "Brazil / Brasil": "Brasil"}}}}
        self.assertIn("multiple countries", clarification_issue("Compare US and Brazil revenue", {
            "metric": "revenue"}, "2026-11-08", dictionary))
        self.assertIsNone(clarification_issue("Why did revenue fall this week?", {
            "metric": "revenue"}, "2026-11-08"))

    def test_terminal_clarification_continues_after_kpi_answer(self):
        parse = lambda question, dictionary: {"metric": "revenue" if "revenue" in question.lower() else None}
        clarified = clarify_in_terminal("Why did it drop?", {}, "2026-11-08", parse,
                                        ask=lambda prompt: "revenue")
        self.assertEqual(clarified, "Why did revenue drop?")
        self.assertIsNone(clarification_issue(clarified, parse(clarified, {}), "2026-11-08"))
        supporting = "Why did it fall this week while orders held up? Did we cut prices?"
        self.assertIsNotNone(clarification_issue(supporting, {"metric": "orders"}, "2026-11-08"))
        self.assertTrue(clarify_in_terminal(supporting, {}, "2026-11-08", parse,
                        ask=lambda prompt: "revenue").startswith("Why did revenue fall"))
        self.assertIsNone(clarify_in_terminal("Why did it drop?", {}, "2026-11-08", parse,
                                             ask=lambda prompt: "cancel"))

    def test_state_and_handoff_keep_unresolved_evidence(self):
        state = investigation_state("Why did revenue fall?", {"metric": "revenue"},
            [{"tool": "get_revenue", "evidence_id": "Q1", "ok": True,
              "headline_check": {"anomaly_exists": True}},
             {"tool": "run_sql", "evidence_id": "Q2", "ok": False, "error": "bad SQL"}],
            [{"hypothesis_check": {"hypothesis": "Price cut?", "verdict": "unknown"}}],
            [{"decision": "revise", "issues": ["Check unit price"]}],
            {"tool_calls": 2, "max_tool_calls": 15, "model_calls": 3, "total_tokens": 100},
            "failed_checks", ["Missing price evidence"])
        self.assertEqual(state["queries"][0]["headline_check"], {"anomaly_exists": True})
        self.assertEqual(state["approved_memory_loaded"], [])
        self.assertIn("Q1: get_revenue", handoff_report(state))
        self.assertIn("Missing price evidence", handoff_report(state))
        self.assertIn("Draft hypotheses (unverified)", handoff_report(state))

    def test_cache_avoids_repeat_sql_but_counts_tool_budget(self):
        with TemporaryDirectory() as folder:
            database = Path(folder) / "sample.duckdb"
            con = duckdb.connect(str(database))
            con.execute("CREATE TABLE orders (id INTEGER)")
            con.execute("INSERT INTO orders VALUES (1)")
            con.close()
            tools = QueryTools(database, enable_cache=True)
            try:
                first = tools.run_sql("SELECT COUNT(*) AS count FROM orders")
                second = tools.run_sql("SELECT COUNT(*) AS count FROM orders")
                self.assertEqual(first["rows"], second["rows"])
                self.assertEqual(second["cached_from"], first["evidence_id"])
                self.assertEqual(tools.calls, 2)
                rejected = tools.run_sql("DELETE FROM orders")
                self.assertFalse(rejected["ok"])
                self.assertTrue(tools.run_sql("SELECT COUNT(*) AS count FROM orders")["ok"])
                self.assertEqual(tools.calls, 4)
            finally:
                tools.close()

    def test_multi_report_title(self):
        report = render_report("Revenue dropped", "needs_clarification", {}, [], ["Specify KPI"],
                               method="multi_agent")
        self.assertTrue(report.startswith("# Two-agent investigation"))

    def test_chart_uses_checked_overall_facts(self):
        facts = [{"scope": "Overall question population", "metric": "return_rate", "unit": "%",
                  "current": 0.16, "comparison": 0.08, "baseline": 0.09, "evidence_id": "Q2"}]
        chart = render_summary_chart(facts)
        self.assertIn("16.00%", chart)
        self.assertIn("Q2", chart)
        self.assertIn("![Checked overall KPI comparison](chart.svg)",
                      render_report("Return rate rose", "completed", {}, facts, [], method="multi_agent"))


if __name__ == "__main__":
    unittest.main()
