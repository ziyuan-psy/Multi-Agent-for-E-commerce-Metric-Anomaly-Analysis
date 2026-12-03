"""Regression tests for scope binding and the sessions-as-money report error."""
from pathlib import Path
from datetime import date, timedelta
import copy
import json
import tempfile
import unittest

import yaml

from multi_reporting import bind_headline_values, calendar_context, check_report, explanation_errors, question_target, render_report, report_facts, return_evidence_errors
from scripts.check_report import evaluate_report


class ReportingTests(unittest.TestCase):
    def test_country_return_driver_cannot_bypass_category_or_mix_checks(self):
        prediction = {"metric": "return_rate", "anomaly_exists": True, "root_cause_type": "mix_shift",
                      "main_driver": {"dimension": "country", "value": "Country A"}}
        category = {"tool": "get_return_rates", "ok": True, "dimension": "category", "dominant_member": "Category A",
                    "rows": [{"category": "Category A", "rate_effect": .08, "mix_effect": 0}]}
        country = {"tool": "get_return_rates", "ok": True, "dimension": "country", "dominant_member": "Country A",
                   "rows": [{"country": "Country A", "rate_effect": .04, "mix_effect": 0}]}
        self.assertTrue(any("Missing country" in e for e in return_evidence_errors(prediction, [category])))
        errors = return_evidence_errors(prediction, [category, country])
        self.assertTrue(any("Country mix_shift" in e for e in errors))
        self.assertTrue(any("category='Category A'" in e for e in errors))
        # A real country denominator mix change is still allowed.
        category["rows"][0].update(rate_effect=.001, mix_effect=.002)
        country["rows"][0].update(rate_effect=0, mix_effect=.1)
        self.assertEqual(return_evidence_errors(prediction, [category, country]), [])
        prediction["main_driver"]["value"] = "Invented Country"
        self.assertTrue(return_evidence_errors(prediction, [category, country]))

    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.prediction = {"metric": "revenue", "conclusion": "Traffic grew while conversion remained steady.",
                           "uncertainty": "Campaign details are unavailable.", "hypothesis_check": {"evidence": "The channel evidence supports the increase."}}
        self.trace = [{"tool": "run_sql", "ok": True, "evidence_id": "Q2",
            "query": "SELECT * FROM sample WHERE country = 'United States'", "rows": [
            {"traffic_source": "Email", "current_revenue": 200, "comparison_revenue": 100,
             "baseline_revenue": 100, "current_value": 1110, "comparison_value": 1000, "baseline_8p_mean": 1000},
            {"traffic_source": "Search", "current_revenue": 910, "comparison_revenue": 900,
             "baseline_revenue": 900, "current_value": 1110, "comparison_value": 1000, "baseline_8p_mean": 1000}]},
            {"tool": "get_sessions", "ok": True, "evidence_id": "Q3", "rows": [
                {"session_source": "Adwords", "week_start": "2026-10-26", "sessions": 553, "purchase_sessions": 166, "conversion_rate": 166/553},
                {"session_source": "Adwords", "week_start": "2026-11-02", "sessions": 547, "purchase_sessions": 164, "conversion_rate": 164/547}]}]

    def test_headline_is_bound_to_overall_totals_without_changing_raw_model_output(self):
        bound = bind_headline_values(self.prediction, self.trace)
        self.assertEqual(bound["current_period_value"], 1110)
        self.assertEqual(bound["comparison_period_value"], 1000)
        self.assertEqual(bound["baseline_8p_mean"], 1000)
        self.assertNotIn("current_period_value", self.prediction)
        self.prediction["metric"] = "sessions"
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, self.trace)

    def test_missing_or_mixed_scope_headlines_are_rejected(self):
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, self.trace[1:])
        self.trace[0]["rows"][1]["current_value"] = 910
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, self.trace)

    def test_missing_headlines_require_a_full_template_query_before_another_answer(self):
        partial = [{"tool": "run_sql", "ok": True, "evidence_id": "Q2", "rows": [
            {"traffic_source": "Search", "current_revenue": 200, "comparison_revenue": 300,
             "baseline_revenue": 300}]}]
        weekly = [{"tool": "run_sql", "ok": True, "evidence_id": "Q3", "rows": [
            {"week_start": "2026-11-02", "revenue": 200, "rolling_avg_8_weeks": 300}]},
            {"tool": "run_sql", "ok": True, "evidence_id": "Q4", "rows": [{"avg(revenue)": 300}]}]
        for trace in (partial, partial + weekly):
            with self.subTest(trace=trace), self.assertRaises(ValueError) as raised:
                bind_headline_values(self.prediction, trace)
            message = str(raised.exception)
            self.assertIn("evidence", message)  # Existing revision logic requires a real tool action.
            self.assertIn("Call run_sql now", message)
            self.assertIn("get_schema.revenue_attribution_query_template", message)
            self.assertIn("replace ONLY {country}", message)
            for field in ("current_value", "comparison_value", "baseline_8p_mean"):
                self.assertIn(field, message)
            bound = bind_headline_values(self.prediction, trace + self.trace[:1])
            self.assertEqual(bound["current_period_value"], 1110)

    def test_report_distinguishes_search_money_sessions_and_percent_units(self):
        bound = bind_headline_values(self.prediction, self.trace)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        money = next(f for f in facts if f["scope"] == "Channel Search" and f["metric"] == "revenue")
        sessions = next(f for f in facts if f["scope"] == "Channel Search (Adwords)" and f["metric"] == "sessions")
        rate = next(f for f in facts if f["scope"] == "Channel Search (Adwords)" and f["metric"] == "conversion_rate")
        self.assertEqual((money["unit"], money["current"], money["comparison"]), ("money", 910, 900))
        self.assertEqual((sessions["unit"], sessions["current"], sessions["comparison"]), ("sessions", 547, 553))
        self.assertEqual(rate["unit"], "%")
        text = render_report("Why did revenue grow?", "completed", bound, facts, [])
        self.assertIn("| Channel Search | revenue | money | 910.00 | 900.00 |", text)
        self.assertIn("| Channel Search (Adwords) | sessions | sessions | 547 | 553 |", text)
        self.assertIn("| Channel Search (Adwords) | conversion_rate | % | 29.98 | 30.02 |", text)

    def test_old_sessions_as_revenue_prose_is_blocked_from_published_report(self):
        self.prediction["hypothesis_check"]["evidence"] = "Adwords revenue fell from 553 to 547."
        self.assertTrue(explanation_errors(self.prediction))
        bound = bind_headline_values(self.prediction, self.trace)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        text = render_report("Why did revenue grow?", "failed_checks", bound, facts, ["Revise explanation"])
        self.assertNotIn("Adwords revenue fell", text)
        self.assertIn("Explanation requires revision.", text)

    def test_browser_and_channel_session_facts_keep_their_own_units_and_evidence(self):
        rows = [{"browser": "Browser A", "week_start": str(date(2026, 9, 7) + timedelta(weeks=i)),
                 "sessions": 100, "purchase_sessions": 20, "conversion_rate": .2} for i in range(8)]
        rows.append({"browser": "Browser A", "week_start": "2026-11-02", "sessions": 100,
                     "purchase_sessions": 10, "conversion_rate": .1})
        self.trace.append({"tool": "get_sessions", "ok": True, "evidence_id": "Q4", "rows": rows})
        bound = bind_headline_values(self.prediction, self.trace)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        rate = next(f for f in facts if f["scope"] == "Browser Browser A" and f["metric"] == "conversion_rate")
        self.assertAlmostEqual(rate["baseline"], .2)
        self.assertEqual((rate["current"], rate["unit"], rate["evidence_id"]), (.1, "%", "Q4"))
        text = render_report("Why did US revenue change?", "completed", bound, facts, [])
        self.assertIn("| Browser Browser A | conversion_rate | % | 10.00 | 20.00 | 20.00 | Q4 |", text)
        self.assertIn("| Channel Search (Adwords) | sessions | sessions |", text)

    def test_validated_revenue_takes_priority_over_later_handwritten_totals(self):
        verified = copy.deepcopy(self.trace[0])
        verified.update(tool="get_revenue", evidence_id="Q4", query=verified["query"].replace("'United States'", "?"),
                        parameters=["United States"])
        self.trace += [verified, {"tool": "run_sql", "ok": True, "evidence_id": "Q5", "rows": [
            {"traffic_source": "Wrong", "current_value": 99, "comparison_value": 98,
             "baseline_8p_mean": 97, "current_revenue": 99, "baseline_revenue": 97}]}]
        bound = bind_headline_values(self.prediction, self.trace)
        self.assertEqual(bound["baseline_8p_mean"], 1000)
        checked = check_report("Why did US revenue change?", "completed", bound, self.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        self.assertEqual(checked["calendar"]["country"], "United States")
        self.assertEqual(checked["contribution"]["evidence_id"], "Q4")

    def test_overall_revenue_aliases_bind_identically_in_json_and_report(self):
        for current in ("current_value", "current_revenue"):
            for previous in ("comparison_value", "comparison_revenue"):
                with self.subTest(current=current, previous=previous):
                    row = {current: 1110, previous: 1000, "baseline_8p_mean": 1000}
                    trace = [{"tool": "run_sql", "ok": True, "evidence_id": "Q1", "rows": [row]}]
                    original = dict(row)
                    bound = bind_headline_values(self.prediction, trace)
                    facts = report_facts(bound, trace, self.calendar, self.dictionary)
                    self.assertEqual(bound["current_period_value"], 1110)
                    self.assertEqual(bound["comparison_period_value"], 1000)
                    self.assertEqual(facts[0]["current"], bound["current_period_value"])
                    self.assertEqual(facts[0]["comparison"], bound["comparison_period_value"])
                    self.assertEqual(facts[0]["unit"], "money")
                    self.assertEqual(row, original)

    def test_canonical_totals_take_priority_over_later_channel_aliases(self):
        self.trace.append({"tool": "run_sql", "ok": True, "evidence_id": "Q4", "rows": [
            {"traffic_source": "Email", "current_revenue": 200,
             "comparison_revenue": 100, "baseline_8p_mean": 100}]})
        bound = bind_headline_values(self.prediction, self.trace)
        self.assertEqual(bound["current_period_value"], 1110)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        self.assertEqual(facts[0]["current"], 1110)

    def test_revenue_aliases_still_reject_mixed_channel_scope(self):
        trace = [{"tool": "run_sql", "ok": True, "evidence_id": "Q1", "rows": [
            {"current_revenue": 200, "comparison_revenue": 100, "baseline_8p_mean": 100},
            {"current_revenue": 910, "comparison_revenue": 900, "baseline_8p_mean": 900}]}]
        with self.assertRaisesRegex(ValueError, "overall population"):
            bind_headline_values(self.prediction, trace)

    def test_separate_scalar_headlines_retain_each_value_source(self):
        trace = [{"tool": "run_sql", "ok": True, "evidence_id": source, "rows": [{column: value}]}
                 for source, column, value in [("Q1", "current_revenue", 1110),
                    ("Q2", "comparison_revenue", 1000), ("Q3", "baseline_8p_mean", 1000)]]
        bound = bind_headline_values(self.prediction, trace)
        self.assertEqual(bound["current_period_value"], 1110)
        self.assertEqual(bound["comparison_period_value"], 1000)
        self.assertEqual(bound["baseline_8p_mean"], 1000)
        facts = report_facts(bound, trace, self.calendar, self.dictionary)
        self.assertEqual(facts[0]["evidence_id"], "Q1/Q2/Q3")
        self.assertEqual(facts[0]["source_evidence"], {"current_period_value": "Q1",
            "comparison_period_value": "Q2", "baseline_8p_mean": "Q3"})
        self.assertEqual(facts[0]["current"], 1110)

        with self.assertRaisesRegex(ValueError, "session-count evidence"):
            bind_headline_values({**self.prediction, "metric": "sessions"}, trace)

    def test_split_headlines_do_not_take_values_from_dimension_rows(self):
        trace = [{"tool": "run_sql", "ok": True, "evidence_id": "Q1", "rows": [
            {"traffic_source": "Email", "current_revenue": 200}]},
            {"tool": "run_sql", "ok": True, "evidence_id": "Q2", "rows": [{"comparison_revenue": 1000}]},
            {"tool": "run_sql", "ok": True, "evidence_id": "Q3", "rows": [{"baseline_8p_mean": 1000}]}]
        with self.assertRaises(ValueError):
            bind_headline_values(self.prediction, trace)

    def test_calendar_checks_country_and_time_before_accepting_a_calendar_label(self):
        self.assertEqual(calendar_context(self.trace, self.calendar)["matched_events"], [])
        self.trace[0]["query"] = self.trace[0]["query"].replace("United States", "China")
        context = calendar_context(self.trace, self.calendar)
        self.assertEqual(context["country"], "China")
        self.assertEqual(context["matched_events"][0]["overlapping_periods"], ["comparison_period", "baseline"])
        expired = copy.deepcopy(self.calendar)
        expired["events"][0].update(start="2025-10-26", end="2025-11-01")
        self.assertEqual(calendar_context(self.trace, expired)["matched_events"], [])
        self.prediction["root_cause_type"] = "no_anomaly_calendar_effect"
        checked = check_report("Why did US revenue change?", "draft", self.prediction, self.trace, expired, self.dictionary)
        self.assertFalse(checked["passed"])
        self.assertTrue(any("no event matching" in error for error in checked["errors"]))

    def test_code_contribution_describes_normal_variation_and_rejects_incomplete_totals(self):
        self.prediction.update(anomaly_exists=False, root_cause_type="no_anomaly", main_driver=None)
        for row in self.trace[0]["rows"]:
            row["current_value"] = 990
        self.trace[0]["rows"][0]["current_revenue"] = 90
        self.trace[0]["rows"][1]["current_revenue"] = 900
        checked = check_report("Why did US revenue change?", "completed", self.prediction, self.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        self.assertEqual(checked["contribution"]["member"], "Email")
        self.assertEqual(checked["contribution"]["share"], 1)
        self.assertIn("100.00%", " ".join(checked["statements"]))
        self.assertIn("no anomaly driver is assigned", " ".join(checked["statements"]))
        self.trace[0]["rows"][0]["comparison_revenue"] = 99
        self.assertFalse(check_report("Why did US revenue change?", "completed", self.prediction,
                                      self.trace, self.calendar, self.dictionary)["passed"])
        self.trace[0]["rows"][0]["comparison_revenue"] = 100
        self.trace[0]["rows"].pop()
        checked = check_report("Why did US revenue change?", "completed", self.prediction, self.trace, self.calendar, self.dictionary)
        self.assertFalse(checked["passed"])
        self.assertTrue(any("reconcile" in error for error in checked["errors"]))

    def test_model_calendar_and_channel_dominance_claims_are_not_published_or_accepted(self):
        self.prediction["conclusion"] = "Calendar-related effects explain the change and no single channel dominates the delta."
        checked = check_report("Why did US revenue change?", "completed", self.prediction, self.trace, self.calendar, self.dictionary)
        self.assertFalse(checked["passed"])
        self.assertTrue(any("calendar statements" in error for error in checked["errors"]))
        self.assertTrue(any("contribution and ranking" in error for error in checked["errors"]))
        facts = report_facts(self.prediction, self.trace, self.calendar, self.dictionary)
        report = render_report("Why did US revenue change?", "failed_checks", self.prediction, facts, checked["errors"], checked["statements"])
        self.assertNotIn(self.prediction["conclusion"], report)

    def test_missing_channel_columns_request_the_existing_full_template(self):
        trace = copy.deepcopy(self.trace)
        trace[0]["rows"] = [{"current_value": 1110, "comparison_value": 1000, "baseline_8p_mean": 1000}]
        self.prediction["conclusion"] = "Facebook is not the primary driver."
        checked = check_report("Why did US revenue change?", "draft", self.prediction, trace, self.calendar, self.dictionary)
        self.assertFalse(checked["passed"])
        messages = " ".join(checked["errors"])
        self.assertIn("Rewrite these fields: conclusion", messages)
        self.assertIn("including negations", messages)
        self.assertIn("Missing full channel contribution evidence", messages)
        self.assertIn("Call run_sql now", messages)
        self.assertIn("get_schema.revenue_attribution_query_template", messages)

    def test_generic_funnel_mechanism_verb_is_not_a_channel_contribution_claim(self):
        self.prediction["conclusion"] = "A browser-specific funnel issue is contributing to the revenue decline."
        self.assertEqual(explanation_errors(self.prediction), [])
        self.prediction["conclusion"] = "The Search channel is contributing to the revenue decline."
        self.assertTrue(explanation_errors(self.prediction))

    def test_revenue_decomposition_facts_and_identity_are_checked_separately_from_channels(self):
        rows = [{"week_start": str(date(2026, 9, 7) + timedelta(weeks=i)), "orders": 10, "units": 20,
                 "revenue": 1000, "units_per_order": 2, "avg_unit_price": 50, "aov": 100} for i in range(8)]
        rows.append({"week_start": "2026-11-02", "orders": 10, "units": 10, "revenue": 1110,
                     "units_per_order": 1, "avg_unit_price": 111, "aov": 111})
        self.trace.append({"tool": "get_revenue_decomposition", "ok": True, "evidence_id": "Q4", "rows": rows,
                           "period_summary": {"revenue": {"current": 1110, "comparison": 1000, "baseline": 1000}}})
        bound = bind_headline_values(self.prediction, self.trace)
        checked = check_report("Why did US revenue change?", "completed", bound, self.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        price = next(row for row in facts if row["scope"] == "Revenue decomposition" and row["metric"] == "avg_unit_price")
        self.assertEqual((price["current"], price["baseline"], price["unit"]), (111, 50, "money"))
        text = render_report("Why did US revenue change?", "completed", bound, facts, [], checked["statements"])
        self.assertIn("| Revenue decomposition | units_per_order | decimal | 1 | 2 | 2 | Q4 |", text)
        self.assertIn("verified per week", text)
        rows[-1]["units_per_order"] = 3
        self.assertFalse(check_report("Why did US revenue change?", "completed", bound, self.trace, self.calendar, self.dictionary)["passed"])

    def test_separate_report_acceptance_catches_tampering_without_changing_completed_result(self):
        bound = bind_headline_values(self.prediction, self.trace)
        question = "Why did US revenue change?"
        checked = check_report(question, "completed", bound, self.trace, self.calendar, self.dictionary)
        facts = report_facts(bound, self.trace, self.calendar, self.dictionary)
        report = render_report(question, "completed", bound, facts, [], checked["statements"])
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            result = {"question": question, "status": "completed", "prediction": bound, "checks": []}
            (folder / "result.json").write_text(json.dumps(result), encoding="utf-8")
            (folder / "queries.json").write_text(json.dumps(self.trace), encoding="utf-8")
            (folder / "report.md").write_text(report, encoding="utf-8")
            self.assertTrue(evaluate_report(folder)["passed"])
            (folder / "report.md").write_text(report.replace("90.91%", "10.00%"), encoding="utf-8")
            self.assertFalse(evaluate_report(folder)["passed"])
            self.assertEqual(json.loads((folder / "result.json").read_text(encoding="utf-8")), result)

    def test_original_question_metric_and_global_scope_reject_a_consistent_us_revenue_report(self):
        prediction = bind_headline_values(self.prediction, self.trace)
        checked = check_report("Why did the return rate rise?", "completed", prediction, self.trace, self.calendar, self.dictionary)
        self.assertFalse(checked["passed"])
        messages = " ".join(checked["errors"])
        self.assertIn("Original question metric", messages)
        self.assertIn("overall scope is all countries", messages)
        self.assertEqual(question_target("Tell us why the return rate rose", self.dictionary), {"metric":"return_rate", "country":None, "department":None, "traffic_source":None})

    def test_global_return_rate_headline_and_report_scope_stay_separate_from_revenue(self):
        row = {"scope":"Overall", "current_value":.1, "comparison_value":.08, "baseline_8p_mean":.08,
               "current_numerator":10, "current_denominator":100, "comparison_numerator":8,
               "comparison_denominator":100, "baseline_numerator":8, "baseline_denominator":100}
        overall = {"tool":"get_return_rates", "ok":True, "evidence_id":"Q6", "dimension":"overall",
                   "scope_country":None, "rows":[row]}
        prediction = {**self.prediction, "metric":"return_rate"}
        trace = [overall, {**self.trace[0], "tool":"get_revenue", "evidence_id":"Q7"}]
        bound = bind_headline_values(prediction, trace)
        self.assertEqual(bound["current_period_value"], .1)
        checked = check_report("Why did the return rate rise?", "completed", bound, trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(bound, trace, self.calendar, self.dictionary)
        text = render_report("Why did the return rate rise?", "completed", bound, facts, [], checked["statements"])
        self.assertIn("| Overall question population | return_rate | % | 10.00 | 8.00 | 8.00 | Q6 |", text)
        self.assertNotIn("| Channel", text)
        self.assertNotIn("Revenue uses", text)
        trace.append({**overall, "dimension":"category", "scope_country":"United States", "rows":[]})
        self.assertTrue(any("breakdown scope" in error for error in check_report(
            "Why did the return rate rise?", "completed", bound, trace, self.calendar, self.dictionary)["errors"]))
        trace.pop()
        overall["scope_country"] = "United States"
        checked = check_report("Why did the return rate rise?", "completed", bound, trace, self.calendar, self.dictionary)
        self.assertFalse(checked["passed"])
        with self.assertRaisesRegex(ValueError, "get_return_rates"):
            bind_headline_values(prediction, trace[1:])
