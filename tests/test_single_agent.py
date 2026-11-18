"""Offline boundary tests: no credentials, model requests, or gold answers."""
from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb

from agent_tools import BudgetExceeded, QueryTools
from single_agent import check_prediction, missing_query_actions, output_format, revision_tool_mode


class QueryBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = Path(self.directory.name) / "sample.duckdb"
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE users AS SELECT 1 AS id, 'Brasil' AS country, 'private@example.invalid' AS email")
            con.execute("CREATE TABLE orders AS SELECT 10 AS order_id, 1 AS user_id")
            con.execute("""CREATE TABLE events AS SELECT session_id,
                CAST(created_at AS TIMESTAMP) AS created_at, event_type,
                1 AS user_id, 'Chrome' AS browser, 'Facebook' AS traffic_source
                FROM (VALUES
                    ('outside_before', '2026-09-06 23:59:59', 'purchase'),
                    ('baseline_start', '2026-09-07 00:00:00', 'home'),
                    ('sunday', '2026-11-01 23:59:58', 'home'),
                    ('sunday', '2026-11-01 23:59:59', 'purchase'),
                    ('monday', '2026-11-02 00:00:00', 'home'),
                    ('monday', '2026-11-02 00:00:01', 'purchase'),
                    ('current_end', '2026-11-08 23:59:59', 'home'),
                    ('outside_after', '2026-11-09 00:00:00', 'purchase')
                ) AS fixture(session_id, created_at, event_type)""")
        self.tools = QueryTools(self.path)

    def tearDown(self):
        self.tools.close()
        self.directory.cleanup()

    def test_fifteen_calls_and_no_sixteenth_execution(self):
        self.tools.get_schema()
        for _ in range(14):
            self.assertTrue(self.tools.run_sql("SELECT COUNT(*) AS n FROM orders")["ok"])
        with self.assertRaises(BudgetExceeded):
            self.tools.run_sql("SELECT COUNT(*) AS n FROM orders")
        self.assertEqual(self.tools.calls, 15)
        self.assertEqual(len(self.tools.trace), 15)

    def test_no_writes_files_private_columns_or_multi_statements(self):
        for query in ["DELETE FROM orders", "SELECT 1; SELECT 2", "SELECT email FROM users",
                      "SELECT COUNT(*) FROM read_csv('secret.csv')",
                      "SELECT COUNT(*) FROM main.users"]:
            with self.subTest(query=query):
                self.assertFalse(self.tools.run_sql(query)["ok"])
        self.assertEqual(self.tools.run_sql("SELECT COUNT(*) AS n FROM orders")["rows"], [{"n": 1}])
        with self.assertRaises(duckdb.Error):
            self.tools.con.execute("DELETE FROM orders")
        with self.assertRaises(duckdb.Error):
            self.tools.con.execute("SELECT * FROM read_csv('secret.csv')")

    def test_projection_hides_private_fields_even_in_row_structs(self):
        self.assertNotIn("email", self.tools.get_schema()["tables"]["users"])
        rows = self.tools.run_sql("SELECT to_json(users) AS record FROM users")["rows"]
        self.assertNotIn("email", rows[0]["record"])
        self.assertNotIn("private@", rows[0]["record"])
        self.assertEqual(self.tools.run_sql("SELECT * FROM users")["rows"], [{"id": 1, "country": "Brasil"}])

    def test_headline_checks_reject_invented_numbers(self):
        trace = [{"evidence_id": "Q2", "ok": True, "rows": [
            {"current_value": 120, "comparison_value": 110, "baseline_8p_mean": 100}]}]
        prediction = dict(conclusion="Increase", metric="revenue", anomaly_exists=True,
            current_period_value=120, comparison_period_value=110, baseline_8p_mean=100,
            root_cause_type="price_drop", main_driver={"dimension": "category", "value": "Example"},
            hypothesis_check={}, headline_evidence_id="Q2", evidence_ids=["Q2"], uncertainty="")
        self.assertEqual(check_prediction(prediction, trace), [])
        prediction["current_period_value"] = 150
        self.assertTrue(check_prediction(prediction, trace))
        prediction["current_period_value"] = 120
        prediction["anomaly_exists"] = False
        self.assertTrue(check_prediction(prediction, trace))
        prediction["anomaly_exists"] = True
        prediction["metric"] = "Revenue (GMV)"
        self.assertTrue(check_prediction(prediction, trace))
        prediction["metric"] = "revenue"
        prediction["root_cause_type"] = "channel_traffic_spike"
        self.assertTrue(check_prediction(prediction, trace))
        prediction["main_driver"] = {"dimension": "traffic_source", "value": "Email"}
        trace.append({"ok": True, "rows": [{"traffic_source": "Email", "current_revenue": 120,
            "comparison_revenue": 110, "baseline_revenue": 100, "revenue_delta": 20,
            "contribution_share": 1.0}]})
        trace.append({"evidence_id": "Q3", "ok": True, "query": "SELECT ... FROM events",
                      "rows": [{"session_source": "Email", "week_start": week,
                                "sessions": 20, "purchases": 5, "conversion_rate": 0.25}
                               for week in ["2026-10-26", "2026-11-02"]]})
        self.assertEqual(check_prediction(prediction, trace), [])
        trace[-1]["rows"][0]["conversion_rate"] = 1.0
        self.assertTrue(check_prediction(prediction, trace))

    def test_revenue_aliases_accept_evidence_but_reject_wrong_values(self):
        trace = [{"ok": True, "rows": [{"current_revenue": 120,
            "comparison_revenue": 110, "baseline_8p_mean": 100}]}]
        prediction = dict(conclusion="Increase", metric="revenue", anomaly_exists=True,
            current_period_value=120, comparison_period_value=110, baseline_8p_mean=100,
            root_cause_type="price_drop", main_driver={"dimension": "category", "value": "Example"},
            hypothesis_check={}, uncertainty="")
        self.assertEqual(check_prediction(prediction, trace), [])
        prediction["current_period_value"] = 150
        self.assertTrue(check_prediction(prediction, trace))

        prediction["current_period_value"] = 120
        prediction["comparison_period_value"] = 90
        self.assertTrue(check_prediction(prediction, trace))

    def test_no_anomaly_has_no_driver_but_still_requires_a_stated_hypothesis_verdict(self):
        trace = [{"ok": True, "rows": [{"current_value": 101,
            "comparison_value": 102, "baseline_8p_mean": 100}]}]
        prediction = dict(conclusion="Within the normal range.", metric="revenue", anomaly_exists=False,
            current_period_value=101, comparison_period_value=102, baseline_8p_mean=100,
            root_cause_type="no_anomaly", main_driver=None,
            hypothesis_check={"hypothesis": "A channel declined", "verdict": "rejected", "evidence": "The channel stayed steady."},
            uncertainty="")
        for root in ("no_anomaly", "no_anomaly_calendar_effect"):
            prediction["root_cause_type"] = root
            self.assertEqual(check_prediction(prediction, trace), [])
        for root, driver in [("mix_shift", {"dimension": "traffic_source", "value": "Example"}),
                ("mix_shift", None), ("no_anomaly", {"dimension": "traffic_source", "value": "Example"}),
                ("channel_traffic_drop", None)]:
            with self.subTest(root=root, driver=driver):
                prediction.update(root_cause_type=root, main_driver=driver)
                errors = check_prediction(prediction, trace)
                self.assertTrue(any("not anomalous" in error for error in errors))
                # A categorical correction must not force another SQL/session query.
                self.assertFalse(any("evidence" in error or "investigat" in error for error in errors))
        prediction.update(root_cause_type="no_anomaly", main_driver=None)
        prediction["hypothesis_check"]["verdict"] = "not_applicable"
        self.assertTrue(any("stated user hypothesis" in error for error in check_prediction(prediction, trace)))
        prediction["hypothesis_check"]["verdict"] = "supported"
        self.assertEqual(check_prediction(prediction, trace), [])

    def test_calendar_ranges_include_last_day_and_exclude_next_midnight(self):
        periods = self.tools.get_schema()["periods"]
        result = self.tools.get_sessions("Brasil")
        self.assertTrue(result["ok"], result)
        for period, expected in [("baseline", 2), ("comparison_period", 1), ("current_period", 2)]:
            with self.subTest(period=period):
                bounds = periods[period]
                count = sum(row["sessions"] for row in result["rows"]
                            if bounds["start"] <= row["week_start"][:10] < bounds["end_exclusive"])
                self.assertEqual(count, expected)

    def test_session_template_counts_sessions_instead_of_event_rows(self):
        result = self.tools.get_sessions("Brazil")
        self.assertTrue(result["ok"], result)
        rows = result["rows"]
        self.assertEqual(sum(row["sessions"] for row in rows), 4)
        self.assertEqual(sum(row["purchase_sessions"] for row in rows), 2)
        current = next(row for row in rows if row["week_start"].startswith("2026-11-02"))
        self.assertEqual(current["sessions"], 2)
        self.assertEqual(current["conversion_rate"], 0.5)

    def test_session_tool_is_parameterized_and_counts_only_once(self):
        result = self.tools.get_sessions("Brasil' OR 1=1 --")
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["rows"], [])
        self.assertEqual(self.tools.calls, 1)
        self.assertEqual(result["tool"], "get_sessions")
        self.assertEqual(result["parameters"], ["Brasil' OR 1=1 --"])
        self.assertIn("u.country = ?", result["query"])

    def test_site_wide_sessions_include_all_countries_for_channel_and_browser(self):
        self.tools.close()
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("INSERT INTO users VALUES (2, 'Elsewhere', 'other@example.invalid')")
            rows = [(f'other_{week}', date(2026, 9, 7) + timedelta(weeks=week), 'home', 2, 'Firefox', 'Organic') for week in range(9)]
            con.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)", rows)
        self.tools = QueryTools(self.path)
        for country, dimension in [("", "session_source"), ("all countries", "session_source"), (" All Countries ", "browser")]:
            with self.subTest(country=country, dimension=dimension):
                result = self.tools.get_sessions(country, dimension)
                self.assertTrue(result["ok"], result)
                self.assertEqual(result["parameters"], [])
                self.assertIsNone(result["scope_country"])
                self.assertNotIn("u.country = ?", result["query"])
                self.assertEqual(sum(row["sessions"] for row in result["rows"]), 13)
                member = next(row for row in result["period_summary"] if row.get(dimension) in ("Organic", "Firefox"))
                self.assertEqual(member["baseline_sessions"], 1)
                self.assertEqual(member["current_sessions"], 1)
                self.assertEqual(member["sessions_change_vs_baseline"], 0)
        filtered = self.tools.get_sessions("Brazil")
        self.assertEqual(sum(row["sessions"] for row in filtered["rows"]), 4)
        self.assertEqual(filtered["parameters"], ["Brasil"])
        self.assertEqual(filtered["scope_country"], "Brasil")

    def test_raw_event_sql_requires_the_session_tool(self):
        result = self.tools.run_sql("SELECT COUNT(*) AS sessions FROM events")
        self.assertFalse(result["ok"])
        self.assertIn("get_sessions(country)", result["error"])

    def test_browser_sessions_preserve_session_grain_and_reject_other_dimensions(self):
        result = self.tools.get_sessions("Brazil", dimension="browser")
        self.assertTrue(result["ok"], result)
        self.assertEqual({row["browser"] for row in result["rows"]}, {"Chrome"})
        self.assertEqual(sum(row["sessions"] for row in result["rows"]), 4)
        self.assertEqual(sum(row["purchase_sessions"] for row in result["rows"]), 2)
        self.assertNotIn("session_source", result["rows"][0])
        rejected = self.tools.get_sessions("Brazil", dimension="browser; DROP TABLE events")
        self.assertFalse(rejected["ok"])
        self.assertEqual(self.tools.calls, 2)
        self.assertEqual(self.tools.con.execute("SELECT count(*) FROM events").fetchone()[0], 8)

    def test_browser_conversion_cause_needs_matching_eight_week_evidence(self):
        prediction = dict(conclusion="Conversion weakened.", metric="revenue", anomaly_exists=True,
            current_period_value=80, comparison_period_value=100, baseline_8p_mean=100,
            root_cause_type="funnel_conversion_drop", main_driver={"dimension": "browser", "value": "Browser A"},
            hypothesis_check={}, uncertainty="")
        trace = [{"ok": True, "rows": [{"current_value": 80, "comparison_value": 100, "baseline_8p_mean": 100}]}]
        self.assertTrue(any("browser evidence" in error for error in check_prediction(prediction, trace)))
        rows = [{"browser": "Browser A", "week_start": str(date(2026, 9, 7) + timedelta(weeks=i)),
                 "sessions": 100, "purchase_sessions": 30, "conversion_rate": .3} for i in range(8)]
        rows.append({"browser": "Browser A", "week_start": "2026-11-02", "sessions": 100,
                     "purchase_sessions": 15, "conversion_rate": .15})
        trace.append({"tool": "get_sessions", "ok": True, "rows": rows})
        self.assertEqual(check_prediction(prediction, trace), [])
        rows[-1].update(purchase_sessions=30, conversion_rate=.3)
        self.assertTrue(any("does not show" in error for error in check_prediction(prediction, trace)))
        rows[-1].update(purchase_sessions=15, conversion_rate=.3)
        self.assertTrue(any("browser evidence" in error for error in check_prediction(prediction, trace)))

    def test_decomposition_does_not_satisfy_browser_evidence_or_block_a_tool_action(self):
        prediction = dict(conclusion="Conversion weakened.", metric="revenue", anomaly_exists=True,
            current_period_value=80, comparison_period_value=100, baseline_8p_mean=100,
            root_cause_type="funnel_conversion_drop", main_driver={"dimension": "browser", "value": "Browser A"},
            hypothesis_check={}, uncertainty="")
        trace = [{"ok": True, "rows": [{"current_value": 80, "comparison_value": 100, "baseline_8p_mean": 100}]},
                 {"tool": "get_revenue_decomposition", "ok": True, "rows": [{"orders": 80}],
                  "factor_changes": {"orders": -.2, "units_per_order": 0, "avg_unit_price": 0},
                  "dominant_component": "orders"}]
        errors = check_prediction(prediction, trace)
        self.assertTrue(any("browser evidence" in error for error in errors))
        required = missing_query_actions(prediction, trace)
        self.assertIn("get_sessions(country, dimension='browser')", required)
        self.assertEqual(revision_tool_mode(required, 3), "ANY")
        self.assertEqual(revision_tool_mode(required, 15), "NONE")
        rows = [{"browser": "Browser A", "week_start": str(date(2026, 9, 7) + timedelta(weeks=i)),
                 "sessions": 100, "purchase_sessions": 30 if i < 8 else 24,
                 "conversion_rate": .3 if i < 8 else .24} for i in range(9)]
        trace.append({"tool": "get_sessions", "ok": True, "rows": rows})
        self.assertEqual(check_prediction(prediction, trace), [])
        self.assertNotIn("get_sessions(country, dimension='browser')", missing_query_actions(prediction, trace))

    def test_browser_period_summary_separates_stable_traffic_from_conversion_loss(self):
        self.tools.close()
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("DELETE FROM events")
            events = []
            for week in range(9):
                stamp = date(2026, 9, 7) + timedelta(weeks=week)
                for member in ("a", "b"):
                    events.append((f"{week}{member}", stamp, "home", 1, "Browser A", "Email"))
                if week < 8:
                    events.append((f"{week}a", stamp, "purchase", 1, "Browser A", "Email"))
            con.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)", events)
        self.tools = QueryTools(self.path)
        result = self.tools.get_sessions("Brazil", dimension="browser")
        summary = result["period_summary"][0]
        self.assertEqual(summary["baseline_sessions"], 2)
        self.assertEqual(summary["current_sessions"], 2)
        self.assertEqual(summary["sessions_change_vs_baseline"], 0)
        self.assertEqual(summary["baseline_conversion_rate"], .5)
        self.assertEqual(summary["comparison_conversion_rate"], .5)
        self.assertEqual(summary["current_conversion_rate"], 0)
        self.assertEqual(summary["conversion_rate_change_vs_baseline"], -1)
        self.assertEqual(self.tools.calls, 1)

    def test_channel_traffic_claim_needs_an_observed_session_change(self):
        prediction, trace = self.channel_evidence()
        trace[-1]["rows"] += [{"session_source": "Email", "week_start": str(date(2026, 9, 7) + timedelta(weeks=i)),
                               "sessions": 10, "purchase_sessions": 2, "conversion_rate": .2} for i in range(7)]
        current = next(row for row in trace[-1]["rows"] if row["session_source"] == "Email" and row["week_start"] == "2026-11-02")
        current.update(sessions=10, purchase_sessions=2)
        errors = check_prediction(prediction, trace)
        self.assertTrue(any("does not support" in error and "dimension='browser'" in error for error in errors))
        message = " ".join(errors)
        for field in ("root_cause_type", "main_driver.dimension", "main_driver.value", "funnel_conversion_drop"):
            self.assertIn(field, message)

    def test_conversion_loss_with_stable_visits_does_not_support_traffic_loss_hypothesis(self):
        prediction = dict(conclusion="Conversion weakened.", metric="revenue", anomaly_exists=True,
            current_period_value=80, comparison_period_value=100, baseline_8p_mean=100,
            root_cause_type="funnel_conversion_drop", main_driver={"dimension": "browser", "value": "Browser A"},
            hypothesis_check={"hypothesis": "Did we lose traffic?", "verdict": "supported"}, uncertainty="")
        rows = [{"browser": "Browser A", "week_start": str(date(2026, 9, 7) + timedelta(weeks=i)),
                 "sessions": 100, "purchase_sessions": 30, "conversion_rate": .3} for i in range(8)]
        rows.append({"browser": "Browser A", "week_start": "2026-11-02", "sessions": 100, "purchase_sessions": 15, "conversion_rate": .15})
        trace = [{"ok": True, "rows": [{"current_value": 80, "comparison_value": 100, "baseline_8p_mean": 100}]},
                 {"tool": "get_sessions", "ok": True, "rows": rows}]
        self.assertTrue(any("verdict='rejected'" in error for error in check_prediction(prediction, trace)))
        prediction["hypothesis_check"]["verdict"] = "rejected"
        self.assertEqual(check_prediction(prediction, trace), [])

    def test_unknown_cte_names_are_reported_and_corrected_query_executes(self):
        rejected = self.tools.run_sql("WITH current AS (SELECT 1 AS sessions) SELECT sessions FROM current_calc")
        self.assertFalse(rejected["ok"])
        self.assertIn("Unknown table/CTE 'current_calc'", rejected["error"])
        self.assertIn("same run_sql call", rejected["error"])
        fixed = self.tools.run_sql("WITH current_calc AS (SELECT 1 AS sessions) SELECT sessions FROM current_calc")
        self.assertEqual(fixed["rows"], [{"sessions": 1}])

    @staticmethod
    def channel_evidence():
        prediction = dict(conclusion="Growth", metric="revenue", anomaly_exists=True,
            current_period_value=1110, comparison_period_value=1000, baseline_8p_mean=1000,
            root_cause_type="channel_traffic_spike",
            main_driver={"dimension": "traffic_source", "value": "Email"},
            hypothesis_check={}, uncertainty="")
        trace = [{"ok": True, "rows": [
            {"traffic_source": "Email", "current_revenue": 200, "comparison_revenue": 100,
             "baseline_revenue": 100, "revenue_delta": 100, "contribution_share": 100/110,
             "current_value": 1110, "comparison_value": 1000, "baseline_8p_mean": 1000},
            {"traffic_source": "Search", "current_revenue": 910, "comparison_revenue": 900,
             "baseline_revenue": 900, "revenue_delta": 10, "contribution_share": 10/110}]}]
        trace.append({"ok": True, "query": "SELECT ... FROM events", "rows": [
            {"session_source": "Email", "week_start": "2026-10-26", "sessions": 10,
             "purchase_sessions": 2, "conversion_rate": 0.2},
            {"session_source": "Email", "week_start": "2026-11-02", "sessions": 20,
             "purchase_sessions": 4, "conversion_rate": 0.2},
            {"session_source": "Adwords", "week_start": "2026-10-26", "sessions": 100,
             "purchase_sessions": 20, "conversion_rate": 0.2},
            {"session_source": "Adwords", "week_start": "2026-11-02", "sessions": 100,
             "purchase_sessions": 20, "conversion_rate": 0.2}]})
        return prediction, trace

    def test_attribution_selects_increment_not_largest_revenue(self):
        prediction, trace = self.channel_evidence()
        self.assertEqual(check_prediction(prediction, trace), [])
        prediction["main_driver"]["value"] = "Search"
        self.assertTrue(any("revenue_delta" in error for error in check_prediction(prediction, trace)))
        prediction["main_driver"]["value"] = "Email"
        trace[0]["rows"][0]["contribution_share"] = 0.5
        self.assertTrue(any("reconcile" in error for error in check_prediction(prediction, trace)))
        prediction, trace = self.channel_evidence()
        trace[0]["rows"] = trace[0]["rows"][:1]
        self.assertTrue(any("reconcile" in error for error in check_prediction(prediction, trace)))

    def test_orders_decomposition_does_not_replace_a_supported_channel_driver(self):
        prediction, trace = self.channel_evidence()
        trace[0]["tool"] = "get_revenue"
        trace[1]["tool"] = "get_sessions"
        self.assertEqual(check_prediction(prediction, trace), [])
        trace.append({"tool": "get_revenue_decomposition", "ok": True, "rows": [{"orders": 111}],
                      "factor_changes": {"orders": .11, "units_per_order": 0, "avg_unit_price": 0},
                      "dominant_component": "orders"})
        self.assertEqual(check_prediction(prediction, trace), [])
        self.assertEqual(prediction["main_driver"], {"dimension": "traffic_source", "value": "Email"})
        self.assertEqual(revision_tool_mode(missing_query_actions(prediction, trace), 4), "NONE")

    def test_session_evidence_must_match_driver_and_both_weeks(self):
        for missing in ["channel_label", "matching_channel", "comparison_week"]:
            with self.subTest(missing=missing):
                prediction, trace = self.channel_evidence()
                if missing == "channel_label":
                    for row in trace[-1]["rows"]:
                        row.pop("session_source")
                elif missing == "matching_channel":
                    trace[-1]["rows"] = [row for row in trace[-1]["rows"] if row["session_source"] == "Adwords"]
                else:
                    trace[-1]["rows"] = [row for row in trace[-1]["rows"] if row["week_start"] == "2026-11-02"]
                self.assertTrue(any("session_source" in error for error in check_prediction(prediction, trace)))

    def test_attribution_computes_contributions_from_equivalent_baseline_alias(self):
        prediction, trace = self.channel_evidence()
        trace.insert(0, {"ok": True, "rows": [{"current_value": 1110,
            "comparison_value": 1000, "baseline_8p_mean": 1000}]})
        for row in trace[1]["rows"]:
            row["baseline_8p_mean"] = row.pop("baseline_revenue")
            row.pop("revenue_delta")
            row.pop("contribution_share")
        self.assertEqual(check_prediction(prediction, trace), [])
        prediction["main_driver"]["value"] = "Search"
        self.assertTrue(any("revenue_delta" in error for error in check_prediction(prediction, trace)))

    def test_revenue_template_computes_country_totals_and_channel_contributions(self):
        self.tools.close()
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("ALTER TABLE users ADD COLUMN traffic_source VARCHAR")
            con.execute("UPDATE users SET traffic_source = 'Email'")
            con.execute("INSERT INTO users VALUES (2, 'Brasil', 'unused@example.invalid', 'Search'), (3, 'Elsewhere', 'other@example.invalid', 'Other')")
            con.execute("CREATE TABLE order_items(user_id INTEGER, created_at TIMESTAMP, sale_price DOUBLE, status VARCHAR)")
            items = [(user, date(2026, 9, 7) + timedelta(weeks=week), value, "Complete")
                     for week in range(8) for user, value in [(1, 100), (2, 900)]]
            items += [(1, date(2026, 11, 2), 200, "Complete"),
                      (1, date(2026, 9, 6), 90000, "Complete"),
                      (1, date(2026, 11, 9), 90000, "Complete"),
                      (1, date(2026, 11, 2), 5000, "Cancelled"),
                      (2, date(2026, 11, 2), 900, "Complete"),
                      (2, date(2026, 11, 2), 10, "Returned"),
                      (3, date(2026, 11, 2), 10000, "Complete")]
            con.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?)", items)
        self.tools = QueryTools(self.path)
        schema = self.tools.get_schema()
        result = self.tools.run_sql(schema["revenue_attribution_query_template"].replace("{country}", "Brasil"))
        self.assertTrue(result["ok"], result)
        rows = result["rows"]
        self.assertEqual([row["traffic_source"] for row in rows], ["Email", "Search"])
        self.assertEqual([row["revenue_delta"] for row in rows], [100, 10])
        self.assertAlmostEqual(rows[0]["contribution_share"], 100/110)
        self.assertEqual(rows[0]["current_value"], 1110)
        self.assertEqual(rows[0]["comparison_value"], 1000)
        self.assertEqual(rows[0]["baseline_8p_mean"], 1000)
        verified = self.tools.get_revenue("Brazil")
        self.assertTrue(verified["ok"], verified)
        self.assertEqual(verified["tool"], "get_revenue")
        self.assertEqual(verified["rows"], rows)
        self.assertEqual(verified["parameters"], ["Brasil"])
        self.assertTrue(verified["headline_check"]["anomaly_exists"])
        self.assertAlmostEqual(verified["headline_check"]["change_vs_eight_week_mean"], .11)
        self.assertEqual(self.tools.calls, 3)
        self.assertEqual(self.tools.get_revenue("Brasil' OR 1=1 --")["rows"], [])

    def test_baseline_contribution_accepts_latest_complete_result_without_previous_column(self):
        prediction, trace = self.channel_evidence()
        stale = [{**row, "baseline_revenue": row["baseline_revenue"] * 8} for row in trace[0]["rows"]]
        trace.insert(0, {"ok": True, "rows": stale})
        for row in trace[1]["rows"]:
            row.pop("comparison_revenue")
        self.assertEqual(check_prediction(prediction, trace), [])

    def test_revenue_decomposition_verifies_basket_size_and_preserves_boundaries(self):
        self.tools.close()
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE order_items(order_id INTEGER, user_id INTEGER, created_at TIMESTAMP, status VARCHAR, sale_price DOUBLE)")
            items = [(week * 10 + order, 1, date(2026, 9, 7) + timedelta(weeks=week), "Complete", 10)
                     for week in range(8) for order in range(2) for _ in range(2)]
            items += [(900 + order, 1, date(2026, 11, 2), "Returned" if order else "Complete", 10) for order in range(2)]
            items += [(999, 1, date(2026, 11, 2), "Cancelled", 9000),
                      (998, 1, date(2026, 9, 6), "Complete", 9000),
                      (997, 1, date(2026, 11, 9), "Complete", 9000)]
            con.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", items)
        self.tools = QueryTools(self.path)
        result = self.tools.get_revenue_decomposition("Brazil")
        self.assertTrue(result["ok"], result)
        self.assertEqual(len(result["rows"]), 9)
        self.assertEqual(self.tools.calls, 1)
        self.assertEqual(result["parameters"], ["Brasil"])
        self.assertEqual(result["period_summary"]["revenue"], {"current": 20, "comparison": 40, "baseline": 40})
        self.assertEqual(result["period_summary"]["orders"]["current"], 2)
        self.assertEqual(result["factor_changes"], {"orders": 0, "units_per_order": -.5, "avg_unit_price": 0})
        self.assertEqual(result["dominant_component"], "units_per_order")
        reference = result["identity_reference"]
        self.assertEqual(reference["orders"] * reference["units_per_order"] * reference["avg_unit_price"], 40)
        prediction = dict(conclusion="Customers bought fewer items per order.", metric="revenue", anomaly_exists=True,
            current_period_value=20, comparison_period_value=40, baseline_8p_mean=40,
            root_cause_type="aov_drop_basket_size", main_driver={"dimension": "revenue_decomposition", "value": "units_per_order"},
            hypothesis_check={"hypothesis": "", "evidence": "", "verdict": "not_applicable"}, uncertainty="")
        trace = [{"ok": True, "rows": [{"current_value": 20, "comparison_value": 40, "baseline_8p_mean": 40}]}, result]
        self.assertEqual(check_prediction(prediction, trace), [])
        prediction["main_driver"]["value"] = "avg_unit_price"
        self.assertTrue(any("selects" in error for error in check_prediction(prediction, trace)))
        self.assertEqual(self.tools.get_revenue_decomposition("Brasil' OR 1=1 --")["rows"], [])

    def test_general_why_schema_has_no_invented_hypothesis_but_keeps_explicit_concerns(self):
        schema = output_format(["revenue"], "Why did revenue fall even though orders look stable?")["json_schema"]["schema"]
        props = schema["properties"]
        self.assertIn("revenue_decomposition", props["main_driver"]["properties"]["dimension"]["enum"])
        hypothesis = props["hypothesis_check"]["properties"]
        self.assertEqual(hypothesis["verdict"]["enum"], ["not_applicable"])
        self.assertEqual(hypothesis["hypothesis"]["enum"], [""])
        for question in ("Why did revenue fall? Is something wrong with Facebook?", "US revenue fell. Did we lose traffic?",
                         "Why did revenue fall because of a price problem?"):
            with self.subTest(question=question):
                fields = output_format(["revenue"], question)["json_schema"]["schema"]["properties"]["hypothesis_check"]["properties"]
                self.assertIn("supported", fields["verdict"]["enum"])

    def test_return_rate_queries_preserve_all_countries_cancelled_boundary_and_weekly_mean(self):
        self.tools.close()
        with duckdb.connect(str(self.path), config={"threads": 1}) as con:
            con.execute("INSERT INTO users VALUES (2, 'Elsewhere', 'other@example.invalid')")
            con.execute("CREATE TABLE products AS SELECT 1 AS id, 'Jeans' AS category UNION ALL SELECT 2, 'Shirts'")
            con.execute("CREATE TABLE order_items(user_id INTEGER, product_id INTEGER, created_at TIMESTAMP, status VARCHAR)")
            items = []
            for week in range(9):
                stamp = date(2026, 9, 7) + timedelta(weeks=week)
                for user, product, returned, complete, cancelled in [(1, 1, 5 if week==8 else 1, 5 if week==8 else 9, 90),
                                                                    (2, 2, 2, 18, 2)]:
                    for status, count in [("Returned", returned), ("Complete", complete), ("Cancelled", cancelled)]:
                        items += [(user, product, stamp, status)] * count
            items += [(1, 1, date(2026, 9, 6), "Returned"), (1, 1, date(2026, 11, 9), "Returned")]
            con.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?)", items)
        self.tools = QueryTools(self.path)
        overall = self.tools.get_return_rates()
        category = self.tools.get_return_rates("category")
        country = self.tools.get_return_rates("country")
        self.assertTrue(overall["ok"], overall)
        self.assertTrue(category["ok"], category)
        self.assertTrue(country["ok"], country)
        row = overall["rows"][0]
        self.assertEqual((row["current_numerator"], row["current_denominator"]), (7, 30))
        self.assertAlmostEqual(row["current_value"], 7/30)
        self.assertAlmostEqual(row["baseline_8p_mean"], .1)
        self.assertIsNone(overall["scope_country"])
        self.assertEqual(category["dominant_member"], "Jeans")
        jeans = next(row for row in category["rows"] if row["category"] == "Jeans")
        self.assertAlmostEqual(jeans["current_value"], .5)
        self.assertAlmostEqual(jeans["rate_effect"], .4/3)
        scoped = self.tools.get_return_rates(country="Brazil")
        self.assertEqual(scoped["parameters"], ["Brasil"])
        self.assertEqual(scoped["scope_country"], "Brasil")
        self.assertAlmostEqual(scoped["rows"][0]["current_value"], .5)
        self.assertEqual(self.tools.get_return_rates(country="Brasil' OR 1=1 --")["rows"], [])
        self.assertFalse(self.tools.get_return_rates("invalid")["ok"])
        self.assertEqual(self.tools.calls, 6)
        prediction = dict(conclusion="Returns rose in this category.", metric="return_rate", anomaly_exists=True,
            current_period_value=7/30, comparison_period_value=.1, baseline_8p_mean=.1,
            root_cause_type="category_return_spike", main_driver={"dimension":"category","value":"Jeans"},
            hypothesis_check={"hypothesis":"","evidence":"","verdict":"not_applicable"}, uncertainty="")
        self.assertEqual(check_prediction(prediction, [overall, category]), [])
        prediction["main_driver"]["value"] = "Shirts"
        self.assertTrue(check_prediction(prediction, [overall, category]))
        prediction["main_driver"] = {"dimension": "country", "value": country["dominant_member"]}
        prediction["root_cause_type"] = "mix_shift"
        self.assertTrue(any("Country mix_shift" in error for error in check_prediction(prediction, [overall, category, country])))

    def test_return_rate_native_schema_cannot_switch_to_revenue(self):
        fields = output_format(["return_rate", "revenue"], "Why did the return rate rise?")["json_schema"]["schema"]["properties"]
        self.assertEqual(fields["metric"]["enum"], ["return_rate"])


if __name__ == "__main__":
    unittest.main()
