"""Department revenue keeps product scope across headline, identity and report checks."""
import copy
from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest

import duckdb
import yaml

from multi_agent_tools import QueryTools
from multi_reporting import bind_headline_values, category_price_feedback, check_report, explanation_errors, question_target, render_report, report_facts, report_view
from multi_investigator import check_prediction, missing_query_actions


class DepartmentScopeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        path = Path(self.directory.name) / "sample.duckdb"
        with duckdb.connect(str(path), config={"threads": 1}) as con:
            con.execute("CREATE TABLE users(id INTEGER, country VARCHAR, traffic_source VARCHAR)")
            con.execute("INSERT INTO users VALUES (1, 'Brasil', 'Email'), (2, 'Elsewhere', 'Search')")
            con.execute("CREATE TABLE products(id INTEGER, department VARCHAR, category VARCHAR)")
            con.execute("INSERT INTO products VALUES (1, 'Men', 'Seasonal'), (2, 'Women', 'Seasonal'), (3, 'Men', 'Everyday')")
            con.execute("CREATE TABLE order_items(order_id INTEGER, user_id INTEGER, product_id INTEGER, created_at TIMESTAMP, status VARCHAR, sale_price DOUBLE)")
            items = []
            for week in range(9):
                stamp = date(2026, 9, 7) + timedelta(weeks=week)
                # Same order can contain both departments: only its scoped items count.
                items += [(week, 1, 1, stamp, 'Complete', 50 if week == 8 else 100),
                          (week, 1, 2, stamp, 'Complete', 900),
                          (100 + week, 2, 3, stamp, 'Returned', 20),
                          (200 + week, 1, 1, stamp, 'Cancelled', 9999)]
            con.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?, ?)", items)
        self.tools = QueryTools(path)
        root = Path(__file__).resolve().parents[1]
        self.dictionary = yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        self.calendar = yaml.safe_load((root / "config/business_calendar.yaml").read_text(encoding="utf-8"))

    def tearDown(self):
        self.tools.close()
        self.directory.cleanup()

    def test_department_aliases_do_not_match_inside_other_words(self):
        for phrase, expected in [("menswear", "Men"), ("Men", "Men"), ("men's", "Men"),
                                 ("womenswear", "Women"), ("women's", "Women"), ("garments", None)]:
            with self.subTest(phrase=phrase):
                target = question_target(f"Why did {phrase} revenue fall?", self.dictionary)
                self.assertEqual(target, {"metric": "revenue", "country": None, "department": expected,
                                          "traffic_source": None})

    def test_scoped_identity_reconciles_and_country_is_optional_or_intersected(self):
        for country, current, baseline in [("", 70, 120), ("Brazil", 50, 100)]:
            with self.subTest(country=country):
                revenue = self.tools.get_revenue(country, "Men")
                identity = self.tools.get_revenue_decomposition(country, "Men")
                self.assertTrue(revenue["ok"], revenue)
                self.assertTrue(identity["ok"], identity)
                self.assertEqual(revenue["rows"][0]["current_value"], current)
                self.assertEqual(revenue["rows"][0]["baseline_8p_mean"], baseline)
                self.assertEqual(identity["period_summary"]["revenue"]["current"], current)
                self.assertEqual(identity["period_summary"]["revenue"]["baseline"], baseline)
                self.assertEqual(identity["dominant_component"], "avg_unit_price")
                self.assertEqual(identity["scope_department"], "Men")
                self.assertEqual(identity["scope_country"], "Brasil" if country else None)
                for row in identity["rows"]:
                    self.assertAlmostEqual(row["revenue"], row["orders"] * row["units_per_order"] * row["avg_unit_price"])
        malicious = self.tools.get_revenue(department="Men' OR 1=1 --")
        self.assertTrue(malicious["ok"])
        self.assertEqual(malicious["rows"], [])

    def test_runtime_and_report_reject_lost_department_or_invented_country(self):
        question = "Why did menswear (Men) revenue decline compared with last week?"
        self.tools.get_revenue(department="Men")
        draft = {"metric": "revenue", "anomaly_exists": True,
                 "root_cause_type": "price_drop", "main_driver": {"dimension": "revenue_decomposition", "value": "avg_unit_price"},
                 "conclusion": "Average unit price was below its own baseline.", "uncertainty": "",
                 "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}
        self.assertIn("get_revenue_decomposition()", missing_query_actions(draft, self.tools.trace, question))
        self.tools.get_revenue_decomposition(department="Men")
        prediction = bind_headline_values(draft, self.tools.trace)
        original = copy.deepcopy(prediction)
        self.assertIn("get_category_revenue()", missing_query_actions(prediction, self.tools.trace, question))
        self.assertTrue(any("category" in e for e in check_prediction(prediction, self.tools.trace, question)))
        self.assertFalse(check_report(question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)["passed"])
        self.tools.get_category_revenue(department="Men")
        self.assertTrue(any("main_driver.dimension='category'" in e for e in check_prediction(prediction, self.tools.trace, question)))
        self.assertEqual(prediction, original)  # Feedback cannot replace the model's categorical decision.
        prediction = {**prediction, "main_driver": {"dimension": "category", "value": "Seasonal"}}
        self.assertEqual(check_prediction(prediction, self.tools.trace, question), [])
        checked = check_report(question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        report = render_report(question, "completed", prediction, facts, [], checked["statements"], trace=self.tools.trace)
        self.assertIn("Department Men (all countries)", report)
        for scope, value in [("scope_department", None), ("scope_department", "Women"), ("scope_country", "Brasil")]:
            wrong = copy.deepcopy(self.tools.trace)
            wrong[-1][scope] = value
            self.assertTrue(any("original department" in e for e in check_prediction(prediction, wrong, question)))
            self.assertFalse(check_report(question, "completed", prediction, wrong, self.calendar, self.dictionary)["passed"])

    def test_category_prices_units_and_revenue_keep_the_same_population_and_baseline(self):
        categories = self.tools.get_category_revenue(department="Men")
        self.assertTrue(categories["ok"], categories)
        self.assertEqual(categories["parameters"], ["Men"])
        rows = {row["category"]: row for row in categories["rows"]}
        self.assertEqual(set(rows), {"Seasonal", "Everyday"})
        self.assertEqual(sum(row["current_revenue"] for row in rows.values()), 70)
        self.assertEqual(sum(row["baseline_revenue"] for row in rows.values()), 120)
        self.assertEqual(sum(row["current_units"] for row in rows.values()), 2)
        seasonal = rows["Seasonal"]
        self.assertEqual(seasonal["current_avg_unit_price"], 50)
        self.assertEqual(seasonal["comparison_avg_unit_price"], 100)
        self.assertEqual(seasonal["baseline_avg_unit_price"], 100)
        self.assertEqual(seasonal["baseline_price_weeks"], 8)
        self.assertEqual(seasonal["price_change_vs_baseline"], -.5)
        self.assertEqual(seasonal["units_change_vs_baseline"], 0)
        country = self.tools.get_category_revenue("Brazil", "Men")
        self.assertTrue(country["ok"], country)
        self.assertEqual([row["category"] for row in country["rows"]], ["Seasonal"])
        self.assertEqual(country["parameters"], ["Men", "Brasil"])

    def test_wrong_category_flat_price_or_inconsistent_totals_fail_without_overwriting(self):
        question = "Why did menswear revenue fall?"
        self.tools.get_revenue(department="Men")
        self.tools.get_revenue_decomposition(department="Men")
        self.tools.get_category_revenue(department="Men")
        prediction = bind_headline_values({"metric": "revenue", "anomaly_exists": True, "root_cause_type": "price_drop",
            "main_driver": {"dimension": "category", "value": "Everyday"},
            "conclusion": "Price was below its baseline.", "uncertainty": "",
            "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}, self.tools.trace)
        original = copy.deepcopy(prediction)
        errors = check_prediction(prediction, self.tools.trace, question)
        self.assertTrue(any("Seasonal" in e for e in errors))
        self.assertTrue(any("own-unit-price decline" in e for e in errors))
        self.assertEqual(prediction, original)
        prediction["main_driver"]["value"] = "Seasonal"
        for field in ("current_revenue", "baseline_units"):
            wrong = copy.deepcopy(self.tools.trace)
            wrong[-1]["rows"][0][field] += 10
            self.assertTrue(any("reconcile" in e for e in check_prediction(prediction, wrong, question)))
            self.assertFalse(check_report(question, "completed", prediction, wrong, self.calendar, self.dictionary)["passed"])

    def test_category_report_generates_named_facts_but_preserves_raw_text_and_decisions(self):
        question = "Why did menswear revenue fall?"
        self.tools.get_revenue(department="Men")
        self.tools.get_revenue_decomposition(department="Men")
        self.tools.get_category_revenue(department="Men")
        prediction = bind_headline_values({"metric": "revenue", "anomaly_exists": True, "root_cause_type": "price_drop",
            "main_driver": {"dimension": "category", "value": "Seasonal"},
            "conclusion": "The dominant category has the largest contribution to the decline.", "uncertainty": "",
            "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}, self.tools.trace)
        original = copy.deepcopy(prediction)
        self.assertTrue(explanation_errors(prediction))
        view = report_view(prediction, self.tools.trace)
        self.assertIn("Seasonal's revenue was below", view["conclusion"])
        self.assertIn("Seasonal's non-cancelled unit count remained near", view["conclusion"])
        self.assertIn("Seasonal's average unit price was below", view["conclusion"])
        self.assertEqual(explanation_errors(view), [])
        self.assertEqual(prediction, original)
        self.assertEqual({**view, "conclusion": prediction["conclusion"]}, prediction)
        self.assertEqual(check_prediction(prediction, self.tools.trace, question), [])
        checked = check_report(question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertTrue(checked["passed"], checked["errors"])
        facts = report_facts(prediction, self.tools.trace, self.calendar, self.dictionary)
        report = render_report(question, "completed", prediction, facts, [], checked["statements"], trace=self.tools.trace)
        self.assertIn(view["conclusion"], report)
        self.assertNotIn(original["conclusion"], report)
        tampered = report.replace(view["conclusion"], original["conclusion"])
        self.assertFalse(check_report(question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary, tampered)["passed"])
        missing = self.tools.trace[:-1]
        self.assertEqual(report_view(prediction, missing)["conclusion"], original["conclusion"])
        self.assertFalse(check_report(question, "completed", prediction, missing, self.calendar, self.dictionary)["passed"])
        wrong = {**prediction, "main_driver": {"dimension": "category", "value": "Everyday"}}
        self.assertTrue(check_prediction(wrong, self.tools.trace, question))
        self.assertFalse(check_report(question, "completed", wrong, self.tools.trace, self.calendar, self.dictionary)["passed"])

    def test_channel_claim_receives_existing_category_counterevidence_without_overwrite(self):
        question = "Why did menswear revenue fall?"
        self.tools.get_revenue(department="Men")
        self.tools.get_revenue_decomposition(department="Men")
        self.tools.get_category_revenue(department="Men")
        prediction = bind_headline_values({"metric": "revenue", "anomaly_exists": True, "root_cause_type": "channel_traffic_drop",
            "main_driver": {"dimension": "traffic_source", "value": "Email"},
            "conclusion": "Email revenue was below its baseline.", "uncertainty": "",
            "hypothesis_check": {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}}, self.tools.trace)
        original = copy.deepcopy((prediction, self.tools.trace))
        feedback = category_price_feedback(question, prediction, self.tools.trace, self.dictionary)
        self.assertIn("category='Seasonal'", feedback)
        self.assertIn("units changed +0.00%", feedback)
        self.assertIn("unit price changed -50.00%", feedback)
        self.assertIn("price_drop", feedback)
        self.assertIn(feedback, check_prediction(prediction, self.tools.trace, question))
        checked = check_report(question, "completed", prediction, self.tools.trace, self.calendar, self.dictionary)
        self.assertIn(feedback, checked["errors"])
        self.assertEqual((prediction, self.tools.trace), original)
        corrected = {**prediction, "root_cause_type": "price_drop", "main_driver": {"dimension": "category", "value": "Seasonal"}}
        self.assertEqual(check_prediction(corrected, self.tools.trace, question), [])
        self.assertTrue(check_report(question, "completed", corrected, self.tools.trace, self.calendar, self.dictionary)["passed"])
        for field, value in [("price_change_vs_baseline", 0), ("units_change_vs_baseline", -.5), ("baseline_price_weeks", 7)]:
            weak = copy.deepcopy(self.tools.trace)
            weak[-1]["rows"][0][field] = value
            self.assertEqual(category_price_feedback(question, prediction, weak, self.dictionary), "")
        self.assertEqual(category_price_feedback("Why did revenue fall?", prediction, self.tools.trace, self.dictionary), "")
        corroborated = self.tools.trace + [{"tool": "get_sessions", "ok": True, "scope_country": None,
            "period_summary": [{"session_source": "Email", "sessions_change_vs_baseline": -.5}]}]
        self.assertEqual(category_price_feedback(question, prediction, corroborated, self.dictionary), "")


if __name__ == "__main__":
    unittest.main()
