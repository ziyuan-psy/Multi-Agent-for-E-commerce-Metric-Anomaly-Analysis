"""Fixed SQL baseline: public question -> predefined queries -> deterministic rules.

No model client, credentials, case definitions or gold answers are used to solve.
The main branch's series_sql is a pure query builder; build_case/main are never called.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import time
from uuid import uuid4

import pandas as pd
import yaml

from agent_tools import MAX_TOOL_CALLS, QueryTools
from reporting import (calendar_context, check_report, explicit_hypothesis, named_channel_hypothesis,
                       question_target, render_report, report_facts, traffic_loss_question)
from scripts.build_cases import series_sql
from single_agent import check_prediction, general_why_question

ROOT = Path(__file__).resolve().parent


def fixed_target(question, dictionary):
    # A later candidate-cause sentence must not narrow the headline population.
    headline = re.split(r"(?<=[.!?])\s+", question.strip())[0]
    return question_target(headline, dictionary)


def total_session_change(query, calendar):
    totals = {}
    for row in query["rows"]:
        week = str(row["week_start"])[:10]
        totals[week] = totals.get(week, 0) + row["sessions"]
    periods = calendar["periods"]
    current = str(periods["current_period"]["start"])
    baseline = [v for w, v in totals.items() if str(periods["baseline"]["start"]) <= w < current]
    if len(baseline) != 8 or current not in totals or sum(baseline) <= 0:
        raise ValueError("Missing complete overall session baseline.")
    return totals[current] / (sum(baseline) / 8) - 1


def revenue_cause(revenue, decomposition, channels, browsers, categories, threshold):
    """Same fixed priority for every question: factors, conversion, then traffic."""
    factors = decomposition["factor_changes"]
    component = max(factors, key=lambda k: abs(math.log1p(factors[k])))
    if component in ("units_per_order", "avg_unit_price") and factors[component] < -threshold:
        cause = "aov_drop_basket_size" if component == "units_per_order" else "price_drop"
        if categories and component == "avg_unit_price":
            leader = min(categories["rows"], key=lambda r: r["revenue_delta"])
            return cause, {"dimension": "category", "value": leader["category"]}
        return cause, {"dimension": "revenue_decomposition", "value": component}
    # Compare lost converted sessions, rather than the largest percentage in a small slice.
    candidates = [r for r in browsers["period_summary"]
                  if r["conversion_rate_change_vs_baseline"] is not None
                  and r["conversion_rate_change_vs_baseline"] < -threshold
                  and abs(r["sessions_change_vs_baseline"]) <= threshold]
    if candidates:
        leader = max(candidates, key=lambda r:
                     r["current_sessions"] * (r["baseline_conversion_rate"] - r["current_conversion_rate"]))
        return "funnel_conversion_drop", {"dimension": "browser", "value": leader["browser"]}
    delta = revenue["rows"][0]["current_value"] - revenue["rows"][0]["baseline_8p_mean"]
    leader = (max if delta > 0 else min)(revenue["rows"], key=lambda r: r["revenue_delta"])
    mapping = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))["glossary"]["channels"]["mapping"]
    member = next(r for r in channels["period_summary"] if r["session_source"] == mapping[leader["traffic_source"]])
    change = member["sessions_change_vs_baseline"]
    if change is None or abs(change) <= threshold:
        raise ValueError("Fixed rules cannot establish a traffic, conversion or revenue-factor mechanism.")
    cause = "channel_traffic_spike" if change > 0 else "channel_traffic_drop"
    return cause, {"dimension": "traffic_source", "value": leader["traffic_source"]}


def hypothesis_result(question, metric, trace, dictionary, calendar, evidence):
    hypothesis = "" if general_why_question(question) else explicit_hypothesis(question)
    if not hypothesis:
        return {"hypothesis": "", "verdict": "not_applicable", "evidence": ""}
    threshold = dictionary["anomaly_definition"]["threshold"]
    named = named_channel_hypothesis(question, trace, dictionary) if metric == "revenue" else None
    if named and named.get("verdict"):
        supported = named["verdict"] == "supported"
    elif traffic_loss_question(hypothesis) and evidence.get("sessions"):
        supported = total_session_change(evidence["sessions"], calendar) < -threshold
    elif metric == "conversion_rate" and re.search(r"\bconversion\b", hypothesis, re.I):
        supported = bool(evidence["breakdown"].get("own_rate_declines"))
    elif evidence.get("decomposition") and re.search(r"\b(prices?|pricing)\b", hypothesis, re.I):
        supported = evidence["decomposition"]["factor_changes"]["avg_unit_price"] < -threshold
    elif evidence.get("decomposition") and re.search(r"\bfewer orders\b", hypothesis, re.I):
        supported = evidence["decomposition"]["factor_changes"]["orders"] < -threshold
    else:
        raise ValueError("The fixed hypothesis rules do not cover the explicit user concern.")
    return {"hypothesis": hypothesis, "verdict": "supported" if supported else "rejected",
            "evidence": "The query evidence supports the proposed explanation." if supported
                        else "The query evidence does not support the proposed explanation."}


def solve(question, tools, dictionary, calendar, started):
    """No case ID or gold object enters the decision function."""
    target = fixed_target(question, dictionary)
    metric, country, department = target["metric"], target["country"] or "", target["department"] or ""
    if metric not in dictionary["metrics"]:
        raise ValueError("The public question does not identify a supported dictionary metric.")
    if department and metric != "revenue":
        raise ValueError("This minimal playbook supports department scope for revenue only.")

    def query(function, *args, **kwargs):
        if time.perf_counter() - started >= 600:
            raise TimeoutError("600-second playbook limit reached.")
        result = function(*args, **kwargs)
        if result.get("ok") is False or result.get("truncated"):
            raise ValueError(result.get("error", "Incomplete query result."))
        return result

    query(tools.get_schema)
    filters = {k: v for k, v in (("country", country), ("department", department)) if v}
    periods = calendar["periods"]
    sql = series_sql(metric, filters, pd.Timestamp(periods["current_period"]["start"]),
                     pd.Timestamp(periods["comparison_period"]["start"]))
    # Trusted, code-built SQL still uses the same SELECT/privacy/timer/call-budget checks.
    headline = query(tools._execute_sql, sql, "playbook_series")
    tools.trace[-1]["metric"] = metric
    row = headline["rows"][0]
    if any(type(row.get(k)) not in (int, float) or not math.isfinite(row[k])
           for k in ("current_value", "comparison_value", "baseline_8p_mean")) or row["baseline_8p_mean"] <= 0:
        raise ValueError("Headline needs finite values and a positive eight-week baseline.")
    threshold = dictionary["anomaly_definition"]["threshold"]
    anomaly = abs(row["current_value"] / row["baseline_8p_mean"] - 1) > threshold
    cause, driver, evidence = "no_anomaly", None, {}
    if metric == "revenue":
        evidence["revenue"] = query(tools.get_revenue, country, department)
        evidence["decomposition"] = query(tools.get_revenue_decomposition, country, department)
        evidence["sessions"] = query(tools.get_sessions, country)
        evidence["browsers"] = query(tools.get_sessions, country, dimension="browser")
        evidence["categories"] = query(tools.get_category_revenue, country, department) if department else None
        if anomaly:
            cause, driver = revenue_cause(evidence["revenue"], evidence["decomposition"], evidence["sessions"],
                                          evidence["browsers"], evidence["categories"], threshold)
    elif metric in ("return_rate", "conversion_rate", "avg_ship_days", "cancel_rate"):
        method, dimension, default_cause = {
            "return_rate": (tools.get_return_rates, "category", "category_return_spike"),
            "conversion_rate": (tools.get_conversion_rates, "session_source", "funnel_conversion_drop"),
            "avg_ship_days": (tools.get_shipping_times, "distribution_center", "fulfillment_delay_dc"),
            "cancel_rate": (tools.get_cancel_rates, "country", "country_cancel_spike"),
        }[metric]
        query(method, dimension="overall", country=country)
        breakdown = evidence["breakdown"] = query(method, dimension=dimension, country=country)
        if anomaly:
            cause = breakdown.get("mechanism", default_cause)
            driver = {"dimension": dimension, "value": breakdown["dominant_member"]}
    elif metric == "orders":
        query(tools.get_orders, country)
        if anomaly:
            raise ValueError("Anomalous order-count attribution is outside this minimal playbook.")
    elif anomaly:
        raise ValueError(f"Fixed attribution is not implemented for metric {metric!r}.")

    context = calendar_context(tools.trace, calendar, metric)
    if (not anomaly and context["matched_events"] and row["comparison_value"] > 0
            and abs(row["current_value"] / row["comparison_value"] - 1) > threshold
            and any("comparison_period" in event["overlapping_periods"]
                    and "current_period" not in event["overlapping_periods"] for event in context["matched_events"])):
        cause = "no_anomaly_calendar_effect"
    prediction = {
        "method": "sql_playbook", "metric": metric, "anomaly_exists": anomaly,
        "current_period_value": row["current_value"], "comparison_period_value": row["comparison_value"],
        "baseline_8p_mean": row["baseline_8p_mean"], "root_cause_type": cause, "main_driver": driver,
        "hypothesis_check": hypothesis_result(question, metric, tools.trace, dictionary, calendar, evidence),
        "conclusion": "The fixed SQL rules found a change outside the expected baseline range." if anomaly
                      else "The target metric remained within the expected baseline range.",
        "uncertainty": "The observed data support this pattern; the underlying operational trigger is not established.",
    }
    return prediction, target


def investigate(case_id, database, output, split="train"):
    if split not in ("train", "test"):
        raise ValueError("split must be train or test.")
    public = [json.loads(line) for line in (ROOT / f"gold/{split}/cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
    case = next((r for r in public if r["case_id"] == case_id), None)
    if case is None:
        raise ValueError(f"Unknown {split} case: {case_id}.")
    if (output / "result.json").exists():
        raise FileExistsError("Do not overwrite a saved playbook run.")
    output.mkdir(parents=True, exist_ok=True)
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
    started = time.perf_counter()
    tools, prediction, errors, target = None, None, [], None
    trace, status = [], "stopped"
    try:
        tools = QueryTools(database)
        prediction, target = solve(case["question"], tools, dictionary, calendar, started)
        errors = check_prediction(prediction, tools.trace, case["question"])
        report_check = check_report(case["question"], "draft", prediction, tools.trace, calendar, dictionary)
        errors += [e for e in report_check["errors"] if e not in errors]
        status = "failed_checks" if errors else "completed"
    except Exception as error:
        errors = [f"{type(error).__name__}: {error}"]
    finally:
        if tools:
            trace = tools.trace
            tools.close()
    stats = {"tool_calls": tools.calls if tools else 0, "max_tool_calls": MAX_TOOL_CALLS,
             "model_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
             "usage_available": True, "seconds": round(time.perf_counter() - started, 2)}
    facts = report_facts(prediction, trace, calendar, dictionary) if prediction else []
    report_check = check_report(case["question"], status, prediction, trace, calendar, dictionary)
    report = render_report(case["question"], status, prediction or {}, facts, errors, report_check["statements"], trace=trace)
    report_check = check_report(case["question"], status, prediction, trace, calendar, dictionary,
                                report_text=report, runtime_errors=errors)
    result = {**case, "method": "sql_playbook", "model": None, "status": status, "checks": errors, "stats": stats,
              "question_target": target, "prediction": prediction, "model_prediction": None,
              "report_consistency_passed": report_check["passed"]}
    for name, value in (("result.json", result), ("queries.json", trace), ("report_check.json", report_check),
                        ("report_facts.json", facts), ("events.json", [{"event": "fixed_rules", "model_calls": 0}])):
        (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "requests.jsonl").write_text("", encoding="utf-8")
    (output / "report.md").write_text(report, encoding="utf-8")
    print(json.dumps({"status": status, **stats, "output": str(output)}, ensure_ascii=False))
    return 0 if status == "completed" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default="C06")
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    database = args.database or ROOT / f"snap{args.case[1:]}.duckdb"
    output = args.output or ROOT / "runs" / args.case / ("playbook_" + uuid4().hex[:8])
    raise SystemExit(investigate(args.case, database.resolve(), output.resolve(), split=args.split))
