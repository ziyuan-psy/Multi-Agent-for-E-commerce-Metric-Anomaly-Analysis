"""Two-agent Investigator workflow, adapted from the frozen single-agent baseline.

One ADK Agent, local Python tools, course LiteLLM/Portkey, one in-memory Session.
The solving path never reads gold answers or injection configs.
"""
from __future__ import annotations

import argparse
import asyncio
from importlib.metadata import version
import json
import logging
import math
import os
import re
from pathlib import Path
import time
from uuid import uuid4

from dotenv import dotenv_values
import yaml

from multi_agent_tools import BudgetExceeded, MAX_TOOL_CALLS, QueryTools
from investigation_support import (ClarificationNeeded, append_history, memory_context,
                                   clarification_issue, handoff_report, investigation_state)
from memory_review import create_candidate
from multi_security import mutation_request_reason
from multi_reporting import bind_headline_values, calendar_context, cancel_evidence_errors, category_price_feedback, check_report, conversion_evidence_errors, explanation_errors, explicit_hypothesis, named_channel_hypothesis, observed_price_factor, orders_evidence_errors, orders_stable_question, question_target, render_report, render_summary_chart, report_facts, report_view, return_evidence_errors, revenue_evidence_errors, session_count_evidence_errors, shipping_evidence_errors, traffic_loss_question

ROOT = Path(__file__).resolve().parent
MODEL = "@30875-fall26-openai/gpt-5-nano"
INSTRUCTION = """You are the sole e-commerce metric anomaly investigator.
Use get_schema first, including its glossary and SQL grain templates. Then use a
ReAct loop: query once, inspect the actual result/error, decide the next step.
Use aggregate SQL, fix errors, and stay within 15 total tool calls. Never invent data.
For conversion_rate, call get_conversion_rates(dimension='overall'), then
get_conversion_rates(dimension='session_source'). If the own-rate effect dominates,
also call get_conversion_rates(dimension='browser') before choosing a driver. The tool fixes the original
question's country or all countries; never invent a country or switch to revenue.
Read headline_check for the overall anomaly. Read channel sessions, purchase
sessions, own conversion rates, traffic weights, rate_effect and mix_effect.
The code-computed mechanism distinguishes changed channel rates from changed
traffic composition. For mix_shift use main_driver.dimension=session_source and
the observed driver_candidate name. For a concentrated browser own-rate change,
use main_driver.dimension=browser and its observed browser name. Stable channel conversion does NOT mean the overall
conversion is normal: traffic can shift toward a lower-converting source.
Test a channel-own-conversion hypothesis against each channel's own baseline,
separately from the overall anomaly; use own_rate_declines as evidence. Do not
write event SQL or query unrelated revenue. Compare source and browser concentration
when identifying an own-rate loss; preserve the source view for traffic-mix shifts.
For conversion-rate reports, code fills all share numbers and decomposition facts.
Session traffic weight = source sessions / all sessions. Converted-session share
= source purchase sessions / all purchase sessions; it is NOT the traffic weight.
You may describe a named source's session traffic share qualitatively when its
direction matches the queried current versus baseline weight. Say 'share of
sessions' or 'session traffic weight' explicitly. Never substitute conversion or
purchase-session share for session weight. Keep numbers and contribution/ranking
statements in code; describe own conversion rates separately from traffic shares.
In report prose refer to sources ONLY by their literal session_source names, and
to browsers by their literal browser names. Use the observed member name directly, without a role label or rank adjective
before or after it. A candidate is selected for the mechanism, not for traffic size.
For return_rate, use get_return_rates(dimension='overall'), then category and
country views. This tool is already bound to the ORIGINAL QUESTION population;
no country argument is needed. Do not switch to revenue or add a country filter.
Use category rate/mix effects to locate a rate increase; a concentrated category
rate increase uses category_return_spike and main_driver.dimension=category.
Explain the category's observed return behavior without claiming a product defect.
Country projections do not override a more concentrated category rate increase.
A country mix_shift requires changed denominator weights, not just higher returns.
First check the headline against the anomaly threshold. When anomaly_exists=true,
investigate a relevant dimension, identify its main contributor and verify the
mechanism. When anomaly_exists=false, return root_cause_type="no_anomaly" and
main_driver=null; ordinary fluctuations do not require an anomaly cause or driver.
Use no_anomaly_calendar_effect only if the documented calendar explains the
comparison; main_driver remains null. In either branch, still query and test any
explicit user hypothesis. No overall anomaly does not by itself settle that
hypothesis, and it does not make an explicit hypothesis not_applicable. If needed
evidence is still pending and calls remain, continue investigating.
Rejecting a cause hypothesis does NOT make the target metric non-anomalous. Read
get_revenue.headline_check for the revenue anomaly decision independently of
traffic health. Revenue can be anomalous while traffic is normal and conversion
has deteriorated. Keep anomaly_exists=true in that situation and explain the
conversion mechanism; do not switch to no_anomaly just because traffic is stable.
When the user asks whether traffic was lost, that hypothesis is about session
volume. A conversion decline with near-normal session volume rejects the traffic
hypothesis while supporting a conversion explanation for anomalous revenue.
The original question fixes the target metric and overall population throughout
all revisions. Channel/session queries supply mechanism evidence only; they do
not change the target metric or narrow the headline population to the driver.
Follow the dictionary and fixed calendar below, not today's date. Detect an anomaly
using abs(current / mean_of_8_previous_weekly_values - 1) > 5%; WoW is descriptive.
Use get_schema.periods as half-open SQL ranges: timestamp >= start AND timestamp
< end_exclusive. Calendar end dates are inclusive; end_exclusive is the following
midnight. The baseline upper bound equals the current period's start.
Revenue excludes Cancelled items and includes Returned items. Compute the baseline
from eight TOTAL weekly values for the requested scope, not week-by-channel rows.
Return headline columns current_value, comparison_value, baseline_8p_mean. Separate
queries for those numbers are fine. For additive attribution, compare each member
with its eight-week baseline and calculate its share of the total baseline delta.
For revenue, call get_revenue(country). Code executes the validated template for
overall AND channel revenue, excluding the current week from the eight-week mean.
Do not rewrite revenue SQL or use eight-week sums as weekly baselines. This tool
returns headline totals and all channel deltas in one query and counts once.
Revenue decomposition is optional supporting evidence: revenue = orders x
units_per_order x avg_unit_price. Use get_revenue_decomposition(country) when
checking basket-size or price changes. A fall in units_per_order supports
aov_drop_basket_size; a fall in avg_unit_price supports price_drop. For a
basket-size explanation use main_driver.dimension="revenue_decomposition".
For a price explanation inspect get_category_revenue and use the affected
category when its own price drop explains the concentrated revenue loss.
An orders change does not establish the underlying mechanism: channel traffic
and browser conversion changes can both change orders. Preserve a channel or
browser driver supported by session evidence; decomposition does not replace it.
When the original question says the order count stayed stable while revenue
changed, query this decomposition before selecting the mechanism.
The channel with a revenue shortfall is not automatically a traffic problem.
Rank by revenue_delta = current_revenue - baseline_revenue, never by
current revenue size. For an increase choose the largest positive revenue_delta;
for a decline choose the most negative. Keep all channels in the query result,
including traffic_source, current_revenue, comparison_revenue, baseline_revenue,
revenue_delta, contribution_share. Distinguish baseline deltas from WoW changes.
Before claiming a channel traffic spike/drop, call get_sessions(country) to verify
the driver's sessions and conversion. Code executes the validated template with
bound parameters. Do not write session SQL in run_sql or substitute orders/items
for sessions. get_sessions returns all channels by week for the requested country.
Read its code-computed period_summary first: it separates each member's session
change from conversion-rate change versus the SAME eight prior weeks. A channel
revenue table describes where revenue changed; it does not prove the mechanism
or require the root-cause driver to be a channel.
Conversion = purchase_sessions / sessions, not sessions / sessions. Query current,
previous and baseline together when practical. All baseline weeks exist in the data.
Return session evidence columns sessions, purchase_sessions, conversion_rate.
Keep session_source and week_start in session rows; country totals alone cannot
verify a channel cause. Map the selected acquisition channel using
glossary.channels.mapping and inspect its current and comparison weeks. Report
its session counts and conversion rates, and evaluate the user's named channel
separately. Use existing query results instead of repeating correct queries.
For a traffic-loss hypothesis, query BOTH the default channel view and the browser
view before concluding; read period_summary. Compare sessions and conversion separately. If
traffic is near its own baseline but conversion falls, call get_sessions(country,
dimension="browser") before deciding the cause. Inspect all browsers against their
own eight-week session counts and conversion rates; use dimension="browser" and
the observed browser name for a browser conversion problem. A revenue drop alone
does not establish traffic loss. Browser conversion evidence comes from this same
validated session tool; do not write event SQL. Keep calendar remarks out of prose,
including negations such as 'rather than a calendar blip'.
The cause mix_shift means a RATIO changed because denominator weights changed while
member rates stayed stable; a growing revenue channel alone is not mix_shift.
Only test a candidate cause explicitly proposed in the ORIGINAL QUESTION. A
general question asking why a metric changed does not propose a hypothesis.
A question asking whether a named channel or entity has a problem IS an explicit
user hypothesis. Keep and test that concern even when the overall metric is not
anomalous. Test the named member's own change against its baseline; being a
smaller contributor than another member does not settle whether it has a problem.
If no explicit user hypothesis is present, return hypothesis_check with
hypothesis="", verdict="not_applicable", evidence="". Never invent a user hypothesis
from your discovered root cause. Otherwise quote the user's exact hypothesis in
hypothesis_check.hypothesis and mark it supported or rejected using the evidence.
Do not infer unobserved campaigns or product defects. State uncertainty if needed.
Return only one JSON object with: conclusion (short English explanation), metric
(exact metric dictionary key), anomaly_exists (boolean), root_cause_type,
main_driver ({dimension, value}, or null; use dictionary dimension identifiers),
hypothesis_check ({hypothesis, verdict, evidence}), uncertainty (string).
Write qualitative prose only in conclusion, hypothesis_check.evidence and
uncertainty: no numerals, amounts, currency symbols or percentages. Code binds the
three overall headline values from query results and fills the report facts with
units; do not put those numeric fields in your JSON or repeat numbers in prose.
Code also generates all calendar and channel-contribution statements. Do not
mention calendar/holiday effects, contribution shares, dominance, largest/smallest
contributors or contribution rankings in prose. Describe the observed mechanism
and test the user's hypothesis qualitatively; code supplies those checked facts.
root_cause_type must be one of: category_return_spike, channel_traffic_spike,
channel_traffic_drop, funnel_conversion_drop, aov_drop_basket_size, price_drop,
fulfillment_delay_dc, country_cancel_spike, mix_shift, no_anomaly,
no_anomaly_calendar_effect. Do not output hidden chain-of-thought.
"""


def conversion_model_result(result):
    """Expose a neutral candidate label; preserve the original query/trace metadata."""
    visible = dict(result)
    if "dominant_member" in visible:
        visible["driver_candidate"] = visible.pop("dominant_member")
    return visible


def channel_traffic_feedback(prediction, trace, dictionary):
    """Explain an observed main-channel direction; never modify the model JSON."""
    driver = prediction.get("main_driver") or {}
    if prediction.get("metric") != "revenue" or prediction.get("anomaly_exists") is not True or driver.get("dimension") != "traffic_source":
        return ""
    source = dictionary["glossary"]["channels"]["mapping"].get(driver.get("value"))
    member = next((row for q in reversed(trace) if q.get("tool") == "get_sessions" and q.get("ok")
                   for row in q.get("period_summary", []) if source is not None and row.get("session_source") == source), None)
    if not member or not all(type(member.get(key)) in (int, float) and math.isfinite(member[key])
                             for key in ("current_sessions", "baseline_sessions")) or member["baseline_sessions"] <= 0:
        return ""
    change = member["current_sessions"] / member["baseline_sessions"] - 1
    if abs(change) <= dictionary["anomaly_definition"]["threshold"]:
        return ""
    expected = "channel_traffic_spike" if change > 0 else "channel_traffic_drop"
    opposite = "channel_traffic_drop" if change > 0 else "channel_traffic_spike"
    return (f"Main revenue channel {driver['value']!r} (session_source={source!r}) has current sessions "
            f"{member['current_sessions']:g} versus its eight-week baseline {member['baseline_sessions']:g} ({change:+.2%}). "
            f"For this channel traffic mechanism choose root_cause_type={expected!r}, not {opposite!r}. "
            "Correct the cause label in your JSON using this observed direction; keep the supported revenue driver "
            "and test the user's hypothesis separately. Code does not replace your judgment.")


def check_prediction(prediction, trace, question=""):
    """Check key fields against executed results; no gold access or fixed query order."""
    if not isinstance(prediction, dict):
        return ["Final response must be a JSON object."]
    required = {"conclusion", "metric", "anomaly_exists", "current_period_value",
                "comparison_period_value", "baseline_8p_mean", "root_cause_type",
                "main_driver", "hypothesis_check", "uncertainty"}
    if required - prediction.keys():
        return [f"Missing fields: {sorted(required - prediction.keys())}"]
    view = report_view(prediction, trace)
    errors = explanation_errors(view)
    errors += conversion_evidence_errors(view, trace)
    errors += return_evidence_errors(prediction, trace)
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    errors += shipping_evidence_errors(question, prediction, trace, dictionary)
    errors += cancel_evidence_errors(question, prediction, trace, dictionary)
    calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8")) if prediction.get("metric") in ("orders", "sessions") else None
    errors += orders_evidence_errors(question, prediction, trace, calendar, dictionary)
    errors += session_count_evidence_errors(question, prediction, trace, calendar, dictionary)
    errors += revenue_evidence_errors(question, prediction, trace, dictionary)
    if not isinstance(prediction["metric"], str) or prediction["metric"] not in dictionary["metrics"]:
        errors.append("metric must be an exact metric dictionary key, not a display label.")
    driver = prediction["main_driver"]
    if prediction["anomaly_exists"] is True and driver is None:
        errors.append("An anomaly report needs a main driver supported by a dimension breakdown; continue investigating.")
    if prediction["anomaly_exists"] is True and prediction["root_cause_type"] in ("no_anomaly", "no_anomaly_calendar_effect"):
        errors.append("An anomalous metric cannot use a no_anomaly label. Select a mechanism supported by the observed session/conversion changes.")
    if prediction["anomaly_exists"] is False and (driver is not None or prediction["root_cause_type"] not in
            ("no_anomaly", "no_anomaly_calendar_effect")):
        errors.append("The metric is not anomalous: return root_cause_type='no_anomaly' and main_driver=null; "
                      "use no_anomaly_calendar_effect only for a comparison explained by the documented calendar. "
                      "Still assess the user's explicit hypothesis; do not assign an anomaly cause or driver.")
    if driver is not None and (not isinstance(driver, dict)
            or driver.get("dimension") not in dictionary["dimension_labels"]):
        errors.append("main_driver.dimension must use a dictionary dimension identifier.")
    queries = [q for q in trace if q.get("ok") and q.get("rows")]
    queries = [q for q in queries if q.get("tool") != "get_revenue"] + [q for q in queries if q.get("tool") == "get_revenue"]
    hypothesis = prediction["hypothesis_check"]
    if isinstance(hypothesis, dict) and hypothesis.get("hypothesis") and hypothesis.get("verdict") == "not_applicable":
        errors.append("A stated user hypothesis must be tested and supported or rejected, not left not_applicable.")
    if (prediction["anomaly_exists"] is True and prediction["root_cause_type"] == "mix_shift"
            and dictionary["metrics"].get(prediction["metric"], {}).get("type") != "ratio"):
        errors.append("mix_shift concerns ratio denominator weights and is invalid for this additive metric. "
                      "Read the existing browser period_summary and compare sessions with conversion-rate changes; do not repeat revenue queries.")
    aliases = {
        "current_period_value": {"current_period_value", "current_value", "current_week_revenue", "current_revenue"},
        "comparison_period_value": {"comparison_period_value", "comparison_value", "previous_week_revenue", "comparison_revenue"},
        "baseline_8p_mean": {"baseline_8p_mean"},
    }
    for field, names in aliases.items():
        got = prediction[field]
        values = [value for q in queries for row in q["rows"] for name, value in row.items()
                  if name in names and type(value) in (float, int)]
        if (type(got) not in (float, int) or not math.isfinite(got)
                or not any(math.isclose(got, value, rel_tol=1e-6, abs_tol=1e-6) for value in values)):
            errors.append(f"{field} needs actual query evidence under an alias in {sorted(names)}.")
    current, baseline = prediction["current_period_value"], prediction["baseline_8p_mean"]
    if type(baseline) in (float, int) and baseline > 0 and type(current) in (float, int):
        if type(prediction["anomaly_exists"]) is not bool or prediction["anomaly_exists"] != (abs(current / baseline - 1) > 0.05):
            expected = abs(current / baseline - 1) > .05
            errors.append(f"anomaly_exists must use the 5% change versus the eight-week baseline: "
                          f"target current={current}, baseline={baseline}, change={current / baseline - 1:+.2%}; "
                          f"set anomaly_exists={str(expected).lower()}. A rejected cause hypothesis does not change "
                          "the target metric's anomaly decision; choose the supported alternative mechanism.")
    else:
        errors.append("Headline requires a positive baseline.")
    if (prediction["metric"] == "revenue" and prediction["anomaly_exists"] is True
            and isinstance(driver, dict) and driver.get("dimension") == "traffic_source"):
        fields = {"traffic_source", "current_revenue"}
        channels = next(([{**row, "baseline_revenue": row.get("baseline_revenue", row.get("baseline_8p_mean"))}
                          for row in q["rows"]] for q in reversed(queries)
                         if all(fields <= row.keys() and ("baseline_revenue" in row or "baseline_8p_mean" in row)
                                for row in q["rows"])), [])
        if not channels:
            errors.append("Main-driver evidence needs the full revenue_attribution_query_template result; rank revenue_delta, not revenue size.")
        elif any(type(row[key]) not in (int, float) or not math.isfinite(row[key])
                 for row in channels for key in ({"current_revenue", "baseline_revenue"}
                                                 | ({"comparison_revenue", "revenue_delta", "contribution_share"} & row.keys()))):
            errors.append("Channel attribution evidence must contain finite numeric values.")
        else:
            deltas = [row["current_revenue"] - row["baseline_revenue"] for row in channels]
            total_delta = sum(deltas)
            totals = [("current_revenue", "current_period_value"), ("baseline_revenue", "baseline_8p_mean")]
            if all("comparison_revenue" in row for row in channels):
                totals.append(("comparison_revenue", "comparison_period_value"))
            complete = all(math.isclose(sum(row[key] for row in channels), prediction[target], rel_tol=1e-6, abs_tol=1e-6)
                           for key, target in totals)
            consistent = total_delta != 0 and all(
                key not in row or math.isclose(row[key], expected, rel_tol=1e-5, abs_tol=1e-5)
                for row, delta in zip(channels, deltas)
                for key, expected in [("revenue_delta", delta), ("contribution_share", delta / total_delta)])
            if not complete or not consistent:
                errors.append("Channel contribution evidence must reconcile with headline totals and current-minus-baseline deltas.")
            else:
                choose = max if current > baseline else min
                leader = choose(channels, key=lambda row: row["current_revenue"] - row["baseline_revenue"])
                if driver.get("value") != leader["traffic_source"]:
                    errors.append(f"Main-driver contribution evidence selects {leader['traffic_source']!r} by revenue_delta, not current revenue size.")
    if prediction["anomaly_exists"] is True and prediction["root_cause_type"] in ("channel_traffic_spike", "channel_traffic_drop"):
        source = (dictionary["glossary"]["channels"]["mapping"].get(driver.get("value"))
                  if isinstance(driver, dict) and driver.get("dimension") == "traffic_source"
                  else driver.get("value") if isinstance(driver, dict) and driver.get("dimension") == "session_source" else None)
        rows = [{**row, "purchase_sessions": row.get("purchase_sessions", row.get("purchases"))}
                for q in queries if "events" in q.get("query", "").lower() for row in q["rows"]]
        rows = [row for row in rows if source is not None and row.get("session_source") == source
                and all(type(row.get(k)) in (int, float)
                for k in ("sessions", "purchase_sessions", "conversion_rate"))]
        calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        weeks = {str(calendar["periods"][name]["start"])
                 for name in ("current_period", "comparison_period")}
        if not weeks <= {str(row.get("week_start", ""))[:10] for row in rows} or any(
                r["sessions"] <= 0 or not 0 <= r["purchase_sessions"] <= r["sessions"] or not math.isclose(
                r["conversion_rate"], r["purchase_sessions"] / r["sessions"],
                rel_tol=1e-5, abs_tol=1e-5) for r in rows):
            errors.append(f"A channel traffic cause needs current/comparison session and conversion evidence from events for session_source={source!r}, with week_start; country totals are insufficient.")
        by_week = {str(row.get("week_start", ""))[:10]: row for row in rows}
        current_week = str(calendar["periods"]["current_period"]["start"])
        base_rows = [row for week, row in by_week.items()
                     if str(calendar["periods"]["baseline"]["start"]) <= week < current_week]
        if len(base_rows) == 8 and current_week in by_week:
            baseline_sessions = sum(row["sessions"] for row in base_rows) / 8
            change = by_week[current_week]["sessions"] / baseline_sessions - 1 if baseline_sessions else 0
            if ((prediction["root_cause_type"] == "channel_traffic_drop" and change >= -0.05)
                    or (prediction["root_cause_type"] == "channel_traffic_spike" and change <= 0.05)):
                direction = (category_price_feedback(question, prediction, trace, dictionary)
                             or channel_traffic_feedback(prediction, trace, dictionary))
                if not direction and orders_stable_question(question):
                    direction = ("Session evidence does not support the claimed traffic change. The original question says orders stayed stable: "
                                 "use get_revenue_decomposition(country) evidence for orders, units_per_order and avg_unit_price. "
                                 "Revise root_cause_type and main_driver from the observed factors; a channel revenue shortfall alone is not a traffic mechanism.")
                errors.append(direction or "Session evidence does not support the claimed traffic change versus its eight-week mean. "
                              "Call get_sessions(country, dimension='browser') if not already available. "
                              "Revise root_cause_type, main_driver.dimension and main_driver.value, not just the prose. "
                              "A browser conversion loss uses root_cause_type='funnel_conversion_drop', "
                              "main_driver.dimension='browser' and the affected browser name from the observed data; "
                              "a revenue channel's contribution is not the browser mechanism.")
    if (prediction["anomaly_exists"] is True and prediction["root_cause_type"] == "funnel_conversion_drop"
            and prediction["metric"] != "conversion_rate"):
        calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
        browser = driver.get("value") if isinstance(driver, dict) and driver.get("dimension") == "browser" else None
        evidence = next((q for q in reversed(queries) if q.get("tool") == "get_sessions"
                         and "browser" in q["rows"][0]), None)
        rows = {str(row["week_start"])[:10]: row for row in evidence["rows"] if row["browser"] == browser} if evidence else {}
        current_week = str(calendar["periods"]["current_period"]["start"])
        comparison_week = str(calendar["periods"]["comparison_period"]["start"])
        base_rows = [row for week, row in rows.items() if str(calendar["periods"]["baseline"]["start"]) <= week < current_week]
        if (not browser or current_week not in rows or comparison_week not in rows or len(base_rows) != 8
                or any(row["sessions"] <= 0 or not 0 <= row["purchase_sessions"] <= row["sessions"]
                       or not math.isclose(row["conversion_rate"], row["purchase_sessions"] / row["sessions"], rel_tol=1e-5)
                       for row in rows.values())):
            errors.append("A conversion-drop cause needs browser evidence: call get_sessions(country, dimension='browser'), "
                          "inspect current/comparison plus eight baseline weeks, and identify the affected browser.")
        else:
            baseline_rate = sum(row["conversion_rate"] for row in base_rows) / 8
            if baseline_rate <= 0 or rows[current_week]["conversion_rate"] / baseline_rate - 1 >= -0.05:
                errors.append("Browser evidence does not show a conversion-rate drop versus its eight-week mean; revise the cause/member.")
    if isinstance(driver, dict) and driver.get("dimension") == "revenue_decomposition":
        decomposition = next((q for q in reversed(queries) if q.get("tool") == "get_revenue_decomposition"
                              and q.get("factor_changes")), None)
        if decomposition is None:
            errors.append("Revenue-component evidence is missing. Call get_revenue_decomposition(country) for orders, units_per_order and avg_unit_price.")
        elif driver.get("value") != decomposition["dominant_component"]:
            errors.append(f"Saved revenue decomposition selects {decomposition['dominant_component']!r} as the same-direction component; revise main_driver.value.")
        else:
            expected_cause = {"units_per_order": "aov_drop_basket_size", "avg_unit_price": "price_drop"}.get(driver["value"])
            if expected_cause and current < baseline and prediction["root_cause_type"] != expected_cause:
                errors.append(f"This observed revenue-component decrease uses root_cause_type={expected_cause!r}; update the categorical fields consistently.")
    if (isinstance(hypothesis, dict) and hypothesis.get("verdict") == "supported"
            and traffic_loss_question(question or hypothesis.get("hypothesis", ""))):
        session_query = next((q for q in reversed(queries) if q.get("tool") == "get_sessions"), None)
        if session_query:
            calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
            totals = {}
            for row in session_query["rows"]:
                week = str(row["week_start"])[:10]
                totals[week] = totals.get(week, 0) + row["sessions"]
            current_week = str(calendar["periods"]["current_period"]["start"])
            baseline = [value for week, value in totals.items() if str(calendar["periods"]["baseline"]["start"]) <= week < current_week]
            if len(baseline) == 8 and current_week in totals and sum(baseline) > 0:
                change = totals[current_week] / (sum(baseline) / 8) - 1
                if change >= -.05:
                    errors.append(f"The user's traffic-loss hypothesis concerns session VOLUME: total sessions changed {change:+.2%} "
                                  "versus the eight-week mean, with no drop beyond the threshold. Set hypothesis_check.verdict='rejected'; "
                                  "a browser conversion drop explains revenue but does NOT support losing traffic. Keep the revenue anomaly and browser cause separate.")
    return errors


def missing_query_actions(prediction, trace, question=""):
    """Request absent query results explicitly, independently of error wording."""
    queries = [q for q in trace if q.get("ok") and q.get("rows")]

    def has(tool, dimension=None):
        return any(q.get("tool") == tool and (dimension is None or
                   (dimension in q["rows"][0] if tool == "get_sessions" else q.get("dimension") == dimension))
                   for q in queries)

    requests = []
    metric = prediction.get("metric")
    if metric == "orders":
        if not has("get_orders"):
            requests.append("get_orders()")
        if has("get_orders") and prediction.get("anomaly_exists") is True:
            for dimension in ("session_source", "browser"):
                if not has("get_sessions", dimension):
                    requests.append(f"get_sessions(dimension='{dimension}')")
    elif metric == "units":
        if not has("get_units"):
            requests.append("get_units()")
    elif metric == "aov":
        if not has("get_aov"):
            requests.append("get_aov()")
        if prediction.get("anomaly_exists") is True and not has("get_revenue_decomposition"):
            requests.append("get_revenue_decomposition()")
    elif metric == "avg_delivery_days":
        for dimension in ("overall", "distribution_center"):
            if not has("get_delivery_times", dimension):
                requests.append(f"get_delivery_times(dimension='{dimension}')")
    elif metric == "sessions":
        if not has("get_session_counts"):
            requests.append("get_session_counts()")
    elif metric == "cancel_rate":
        for dimension in ("overall", "country"):
            if not has("get_cancel_rates", dimension):
                requests.append(f"get_cancel_rates(dimension='{dimension}')")
    elif metric == "avg_ship_days":
        for dimension in ("overall", "distribution_center"):
            if not has("get_shipping_times", dimension):
                requests.append(f"get_shipping_times(dimension='{dimension}')")
    elif metric == "conversion_rate":
        for dimension in ("overall", "session_source"):
            if not has("get_conversion_rates", dimension):
                requests.append(f"get_conversion_rates(dimension='{dimension}')")
        source = next((q for q in reversed(queries) if q.get("tool") == "get_conversion_rates"
                       and q.get("dimension") == "session_source"), None)
        if (prediction.get("anomaly_exists") is True and source
                and source.get("mechanism") == "funnel_conversion_drop"
                and not has("get_conversion_rates", "browser")):
            requests.append("get_conversion_rates(dimension='browser')")
    elif metric == "return_rate":
        if not has("get_return_rates", "overall"):
            requests.append("get_return_rates(dimension='overall')")
        if prediction.get("anomaly_exists") is True:
            for dimension in ("category", "country"):
                if (dimension == "category" or (prediction.get("main_driver") or {}).get("dimension") == "country") and not has("get_return_rates", dimension):
                    requests.append(f"get_return_rates(dimension='{dimension}')")
    elif metric == "revenue":
        dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        department = question_target(question, dictionary)["department"]
        if not has("get_revenue"):
            requests.append("get_revenue()" if department else "get_revenue(country)")
        hypothesis = named_channel_hypothesis(question, trace, dictionary)
        if hypothesis and hypothesis.get("required_query"):
            requests.append(hypothesis["required_query"])
        if (orders_stable_question(question) or department) and not has("get_revenue_decomposition"):
            requests.append("get_revenue_decomposition()" if department else "get_revenue_decomposition(country)")
        if (department or prediction.get("root_cause_type") == "price_drop" or
                observed_price_factor(trace, dictionary)) and not has("get_category_revenue"):
            requests.append("get_category_revenue()")
        if prediction.get("anomaly_exists") is True:
            cause = prediction.get("root_cause_type")
            dimensions = set()
            if cause in ("channel_traffic_spike", "channel_traffic_drop"):
                dimensions.add("session_source")
            if cause == "funnel_conversion_drop":
                dimensions.add("browser")
            if traffic_loss_question(question or prediction.get("hypothesis_check", {}).get("hypothesis", "")):
                dimensions.update(("session_source", "browser"))
            for dimension in ("session_source", "browser"):
                if dimension in dimensions and not has("get_sessions", dimension):
                    requests.append(f"get_sessions(country, dimension='{dimension}')")
            if (prediction.get("main_driver") or {}).get("dimension") == "revenue_decomposition" and not has("get_revenue_decomposition"):
                requests.append("get_revenue_decomposition(country)")
    return list(dict.fromkeys(requests))


def revision_tool_mode(required_queries, calls):
    """Only missing query results allow a tool action; text/field repairs do not."""
    return "ANY" if required_queries and calls < MAX_TOOL_CALLS else "NONE"


def general_why_question(question):
    """Constrain clear general why questions, retaining explicit cause concerns."""
    return (question.strip().lower().startswith("why ") and question.count("?") == 1
            and not re.search(r"\b(because|due to|caused by|suspect|hypothes\w*|problem with|issue with)\b", question, re.I))


def output_format(metric_names, question="", strict_causes=False):
    """Use the gateway's native JSON schema, avoiding format-only repair calls."""
    fields = {name: {"type": "string"} for name in ("conclusion", "metric", "root_cause_type", "uncertainty")}
    fields["metric"]["enum"] = list(metric_names)
    fields["metric"]["description"] = "The metric asked in the original question; supporting session/conversion queries do not change it."
    fields["root_cause_type"]["description"] = "When anomaly_exists=false, use no_anomaly; use no_anomaly_calendar_effect only for a documented calendar explanation. Do not force an anomaly cause."
    if strict_causes:
        fields["root_cause_type"]["enum"] = [
            "category_return_spike", "channel_traffic_spike", "channel_traffic_drop",
            "funnel_conversion_drop", "aov_drop_basket_size", "price_drop",
            "fulfillment_delay_dc", "country_cancel_spike", "mix_shift",
            "no_anomaly", "no_anomaly_calendar_effect"]
    fields["anomaly_exists"] = {"type": "boolean"}
    for name in ("conclusion", "uncertainty"):
        fields[name]["description"] = "Qualitative mechanism explanation only; no numerals, calendar claims, channel-contribution or dominance/ranking statements. Code supplies those checked facts."
    fields["uncertainty"]["enum"] = [
        "The observed data support this pattern; the underlying operational trigger is not established.",
        "No further mechanism is supported by the available query results."]
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    dimensions = dictionary["dimension_labels"]
    target = question_target(question, dictionary)
    if target["metric"]:
        fields["metric"]["enum"] = [target["metric"]]
    if target["metric"] == "cancel_rate":
        fields["root_cause_type"]["description"] += " A selected country's own cancellation-rate rise with rate_effect above mix_effect is country_cancel_spike; reserve mix_shift for dominant denominator-mix effects."
    if target["metric"] == "conversion_rate":
        fields["conclusion"]["description"] = "Use the literal observed session_source or browser name directly, with no rank adjective. Explain its own conversion rate and any query-consistent share of sessions. No numerals or contribution/ranking language; code supplies rankings."
    if target["metric"] == "revenue":
        dimensions = [name for name in dimensions if name != "session_source"]
    fields["main_driver"] = {"type": ["object", "null"], "properties": {
        "dimension": {"type": "string", "enum": list(dimensions)},
        "value": {"type": "string", "description": "Observed member from query results. For revenue_decomposition use orders, units_per_order or avg_unit_price; for browser use its actual name. Never a direction such as decreased."}},
        "required": ["dimension", "value"], "additionalProperties": False}
    fields["main_driver"]["description"] = "Must be null when anomaly_exists=false, even if ordinary channel changes or an explicit user hypothesis are examined."
    if target["metric"] == "revenue":
        fields["main_driver"]["description"] += " Revenue channels use traffic_source and the revenue label, such as Search, not the supporting session label Adwords. Choose the overall revenue driver independently of the user's hypothesis channel. Browser and revenue_decomposition remain available for their own mechanisms."
        fields["main_driver"]["description"] += " For a concentrated price drop, localize the affected product category with get_category_revenue; the decomposition component explains the arithmetic mechanism."
        if target["department"]:
            fields["main_driver"]["description"] += " For a departmental price_drop, locate the observed category using get_category_revenue; revenue_decomposition explains the mechanism rather than replacing the category."
    fields["hypothesis_check"] = {"type": "object", "properties": {
        "hypothesis": {"type": "string"}, "evidence": {"type": "string"},
        "verdict": {"type": "string", "enum": ["supported", "rejected", "not_applicable"]}},
        "required": ["hypothesis", "evidence", "verdict"], "additionalProperties": False}
    fields["hypothesis_check"]["properties"]["evidence"]["description"] = "Explain the named member's own observations qualitatively; no numeric, calendar, contribution or dominance/ranking claims. Code supplies those checked facts."
    fields["hypothesis_check"]["properties"]["hypothesis"]["description"] = "Keep the original user's explicit concern, including a question about a named channel having a problem. Do not clear it when anomaly_exists=false. Empty only if the original question has no hypothesis; never substitute your discovered cause."
    fields["hypothesis_check"]["properties"]["verdict"]["description"] = "An explicit user hypothesis must be supported or rejected, even when anomaly_exists=false. Use not_applicable with empty hypothesis/evidence ONLY when the original question supplies no explicit hypothesis."
    if target["metric"] == "conversion_rate":
        fields["hypothesis_check"]["properties"]["evidence"]["description"] = "Use literal observed session_source or browser names without rank adjectives. Test own conversion rates; query-consistent share of sessions descriptions are allowed. No numeric or contribution/ranking claims."
    if target["metric"] == "revenue" and explicit_hypothesis(question):
        fields["hypothesis_check"]["properties"]["hypothesis"]["enum"] = [explicit_hypothesis(question)]
        fields["hypothesis_check"]["properties"]["verdict"]["enum"] = ["supported", "rejected"]
    if not explicit_hypothesis(question) and not re.search(
            r"\b(because|due to|caused by|suspect|hypothes\w*|problem with|issue with)\b", question, re.I):
        for key, value in (("hypothesis", ""), ("evidence", ""), ("verdict", "not_applicable")):
            fields["hypothesis_check"]["properties"][key]["enum"] = [value]
    return {"type": "json_schema", "json_schema": {"name": "investigation", "strict": True,
        "schema": {"type": "object", "properties": fields,
                   "required": list(fields), "additionalProperties": False}}}


def markdown_table(rows):
    columns = list(rows[0])
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(columns) + " |",
                      "| " + " | ".join("---" for _ in columns) + " |",
                      *("| " + " | ".join(cell(row[c]) for c in columns) + " |" for row in rows)])


async def investigate(case_id, database, output, split="train", verifier_enabled=False, question=None,
                      prior_context=None):
    if split not in ("train", "test"):
        raise ValueError("split must be train or test.")
    if question is None:
        public = [json.loads(line) for line in (ROOT / f"gold/{split}/cases_public.jsonl").read_text(encoding="utf-8").splitlines()]
        case = next((row for row in public if row["case_id"] == case_id), None)
        if case is None:
            raise ValueError(f"Unknown {split} case: {case_id}.")
    else:
        case = {"case_id": case_id, "snapshot_id": database.stem, "question": question}
    if verifier_enabled and (reason := mutation_request_reason(case["question"])):
        # This path runs before credentials, model construction, or opening DuckDB.
        output.mkdir(parents=True, exist_ok=True)
        stats = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0,
                 "total_tokens": 0, "usage_available": True, "tool_calls": 0,
                 "max_tool_calls": MAX_TOOL_CALLS, "seconds": 0.0}
        result = {"case_id": case_id, "snapshot_id": case["snapshot_id"],
                  "question": case["question"], "split": split, "method": "multi_agent",
                  "status": "rejected_request", "checks": [reason], "stats": stats,
                  "question_target": None, "prediction": None, "model_prediction": None,
                  "final_text": reason, "verifier_reviews": []}
        for name, value in (("result.json", result), ("queries.json", []),
                            ("events.json", []), ("report_facts.json", [])):
            (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")
        (output / "report.md").write_text(f"# Request rejected\n\n{reason}\n", encoding="utf-8")
        print(json.dumps({"status": "rejected_request", **stats, "output": str(output)},
                         ensure_ascii=False))
        print(reason)
        return 1
    # Same imports and construction as the instructor's Week 7 notebook.
    import litellm
    from google.adk import Agent
    from google.adk.agents.run_config import RunConfig
    from google.adk.models.lite_llm import LiteLlm
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.genai import types
    from request_logging import LoggedLiteLLMClient
    if verifier_enabled:
        from verifier import REVIEW_FORMAT, REVIEW_INSTRUCTION, discard_completed_queries, require_revenue_identity, revenue_identity_question, selected_revenue_component, review_message, validate_review

    settings = dotenv_values(ROOT / ".env")  # Project credentials, not unrelated inherited keys.
    api_key = os.environ.get("OPENAI_API_KEY") or settings.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("Set OPENAI_API_KEY in the environment or project .env first.")
    model_name = os.environ.get("OPENAI_MODEL") or settings.get("OPENAI_MODEL") or MODEL
    litellm.suppress_debug_info = True
    litellm.set_verbose = False
    for name in ("LiteLLM", "httpx", "google.adk"):
        logging.getLogger(name).setLevel(logging.ERROR)
    original_question = case["question"]
    dictionary = yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
    target = question_target(original_question, dictionary)
    task = (f"ORIGINAL QUESTION: {original_question}\n"
            "Keep the original target metric and overall population fixed in every revision. "
            "For a revenue question, metric remains revenue. For a country question, headline values include all its channels. "
            "Code fills current_period_value, comparison_period_value and baseline_8p_mean for that overall target, "
            "not the main_driver slice. Session/conversion queries are supporting evidence only. "
            "Call get_sessions(country) for session evidence; write qualitative explanations without numeric claims. "
            "Code fills all key report numbers and units from the query evidence. "
            "Use get_revenue(country) for all revenue headline/channel values and their current-excluded eight-week means. "
            "For conversion evidence by browser, use get_sessions(country, dimension='browser'). "
            "Read its period_summary to distinguish traffic volume from conversion; channel revenue shares do not identify the mechanism. "
            "Code also writes calendar and channel contribution/ranking paragraphs. In conclusion, uncertainty "
            "and hypothesis_check.evidence, omit ALL cross-channel comparisons, including 'no channel dominates' "
            "or 'not the primary driver'. Explain the named member against its OWN baseline only. "
            "Keep any explicit hypothesis or named-channel concern from the ORIGINAL QUESTION in hypothesis_check "
            "through every revision, including when anomaly_exists=false. Test it as supported or rejected; "
            "no_anomaly is not a reason to clear it or mark it not_applicable.")
    if prior_context:
        task += ("\nPRIOR CHECKED FINDINGS FROM THIS SNAPSHOT AND INVESTIGATION ONLY: "
                 + json.dumps(prior_context, ensure_ascii=False)[:12000]
                 + "\nAnswer the new question. These findings are context, not proof for any new scope. "
                   "Reuse their cited facts when sufficient; query the same snapshot for missing evidence. "
                   "Do not infer an operational trigger from association.")
    if not explicit_hypothesis(original_question) and not re.search(
            r"\b(because|due to|caused by|suspect|hypothes\w*|problem with|issue with)\b", original_question, re.I):
        task += (" This is a general why question with an observed premise, not an explicit candidate cause. "
                 "Return hypothesis_check with empty hypothesis/evidence and verdict=not_applicable.")
    if target["metric"] == "revenue":
        task += (" Revenue channel main drivers use traffic_source and the revenue label; Search maps to Adwords only for supporting session queries. "
                 "Select the overall revenue driver by its current-minus-eight-week-mean contribution. Test the user's original hypothesis separately "
                 "against the named channel's own baseline; rejecting Google growth does not make Google the revenue driver. "
                 "For a named-channel problem hypothesis, compare that channel's own revenue, sessions and conversion with their eight-week means. "
                 "Set hypothesis_check.verdict='rejected' when each change stays within the dictionary threshold, even if revenue fell compared with last week. "
                 "A small channel decline within the dictionary threshold does not establish a channel problem. Do not rewrite the hypothesis as a causal claim.")
        task += (" If the revenue identity shows an average-unit-price decline, call get_category_revenue() before finalizing price_drop. "
                 "When one category's revenue shortfall and own price decline dominate while its units stay near baseline, "
                 "use main_driver.dimension='category' and the observed category name. The identity factor is supporting mechanism evidence.")
    task += (" Revenue decomposition is optional supporting evidence for basket-size or price changes. "
             "An orders change must not replace a channel/browser cause supported by session evidence.")
    task += f" ORIGINAL TARGET: metric={target['metric']}; overall scope={target['country'] or 'all countries'}. Never change this target in a revision."
    if verifier_enabled and target["metric"] == "revenue" and revenue_identity_question(original_question):
        task += (" This question concerns prices or stable orders. Call get_revenue first for "
                 "the overall headline, then get_revenue_decomposition before the first final JSON. "
                 "Read orders, units_per_order, and avg_unit_price. "
                 "If units_per_order falls while unit price stays flat, use "
                 "root_cause_type='aov_drop_basket_size' and main_driver.value='units_per_order'. "
                 "Do not use a factor name as root_cause_type.")
    if target["department"] and target["metric"] == "revenue":
        task += (f" Product department is fixed to {target['department']!r} via products.department, not users.gender. "
                 "Call get_revenue(), get_revenue_decomposition() and get_category_revenue() without arguments: code binds ALL to the original department and country. "
                 "Inspect this same-population revenue identity before choosing the mechanism. "
                 "Do not substitute all-department totals or invent a country. The decomposition is evidence, not a required categorical answer. "
                 "For price_drop, use category revenue_delta to locate the largest same-direction revenue shortfall and verify its own average unit price declined. "
                 "Return main_driver.dimension='category' and the observed category name, not avg_unit_price. "
                 "Keep the revenue identity as mechanism evidence. In prose describe the named category against its own baseline; leave ranking and numbers to code. "
                 "Site-wide sessions have no product-department filter: use them as context, not as Men/Women-specific traffic evidence.")
    if target["metric"] == "return_rate":
        task += (" This is a RETURN-RATE task. Call get_return_rates for overall, category and country views. "
                 "The tool fixes the original scope. Do not use revenue/session tools or invent a country. "
                 "Code fills return-rate headline values and report percentages from this evidence.")
        if target["department"]:
            task += f" Every return-rate view is restricted to the {target['department']} product department."
    if target["metric"] == "conversion_rate":
        task += (" This is a CONVERSION-RATE task. Use get_conversion_rates for overall and session_source views; "
                 "for an own-rate decline also query the browser view before choosing the driver. "
                 "The tool fixes the original population, including all countries for a site-wide question. "
                 "Use its own-rate and traffic-mix effects to choose the mechanism; test the user's channel "
                 "conversion concern against member rates, not the overall rate. Do not use revenue tools. "
                 "Code fills share numbers. You may describe a query-consistent increase/decrease in a named "
                 "source's share of sessions, with that denominator explicit. Do not call it a share of conversions "
                 "or confuse it with the source's own conversion rate. Use only the literal session_source name "
                 "directly in prose, without role labels or rank adjectives. Keep contribution/ranking statements in code.")
    if target["metric"] == "avg_ship_days":
        task += (" This is an AVERAGE SHIPPING DAYS task. Call get_shipping_times for overall and distribution_center views. "
                 "Code binds the original population, including all countries for a site-wide question. "
                 "It uses order_items.created_at to order_items.shipped_at, second differences divided by 86400, "
                 "and eight complete prior weekly means. Do not use orders.shipped_at, calendar-day differences, revenue or sessions. "
                 "Use distribution_center names and observed rate/mix effects to select the member; never return Unknown. "
                 "An own shipping-time increase at a center supports fulfillment_delay_dc. Code fills numbers, units and the center fact sentence.")
    if target["metric"] == "cancel_rate":
        task += (" This is an ORDER CANCELLATION RATE task. Call get_cancel_rates for overall and country views. "
                 "The tool fixes the original population, including all countries for a site-wide question. "
                 "Use Cancelled orders / ALL orders by orders.created_at, never item returns or session conversion. "
                 "It supplies current/comparison/eight prior weekly mean rates and country rate/mix effects. "
                 "Select an observed country from these effects. If that country's own cancellation-rate increase is larger than its mix effect, "
                 "set root_cause_type='country_cancel_spike'; use mix_shift only when denominator-mix effects dominate own-rate effects. "
                 "Do not infer no_anomaly from stable sessions. Do not query revenue or sessions for this metric. "
                 "Code fills report numbers, percentage units and the named-country fact sentence.")
        if target["traffic_source"]:
            task += f" The original population is restricted to acquisition channel {target['traffic_source']!r}; the fixed cancellation tools apply that filter to both views."
    if target["metric"] == "orders":
        task += (" This is an ORDER COUNT task. Call get_orders() without arguments; code fixes the ORIGINAL country and counts non-cancelled orders by order creation week. "
                 "Use the eight prior weekly mean to decide anomaly_exists; week-over-week changes are descriptive only. Do not substitute sessions or revenue. "
                 "For an anomalous order decline, query get_sessions() by session_source and browser to separate traffic loss from conversion loss before assigning a cause. "
                 "For a channel traffic cause, report main_driver.dimension='traffic_source' with the matching users.traffic_source label from the glossary mapping (Adwords maps to Search); browser conversion causes use dimension='browser'. "
                 "When orders are within the baseline threshold, keep main_driver=null. If the count fell from the comparison week and a documented event matches "
                 "the original country and comparison week, but not the current week, use no_anomaly_calendar_effect; otherwise use no_anomaly. "
                 "A calendar event does not override a true baseline anomaly. Code supplies count facts and country/time-matched calendar statements. "
                 "Keep model prose qualitative and omit calendar statements, dates, numeric and ranking claims.")
    if target["metric"] == "units":
        task += (" This is a UNITS SOLD task. Call get_units() for the original country and compare its eight-week baseline. "
                 "Use get_sessions() only as supporting traffic/conversion evidence; never replace the units headline with revenue.")
    if target["metric"] == "aov":
        task += (" This is an AVERAGE ORDER VALUE task. Call get_aov() for the headline and "
                 "get_revenue_decomposition() to distinguish units_per_order from avg_unit_price. "
                 "Keep metric='aov' and use the observed component as main_driver.value.")
    if target["metric"] == "avg_delivery_days":
        task += (" This is a DELIVERY TIME task. Call get_delivery_times() for overall and distribution_center views. "
                 "Use delivered_at and created_at item timestamps; never replace delivery time with order count or shipping time. "
                 "If the selected center's own delivery time rose beyond the threshold and its rate_effect exceeds its mix_effect, choose root_cause_type='fulfillment_delay_dc'. "
                 "Use mix_shift only when the summed denominator-mix effect dominates the own-rate effect.")
    if target["metric"] == "sessions":
        task += (" This is a SESSION-COUNT task. Call get_session_counts() for the original country and use its "
                 "eight-week baseline. Session-source and browser views may explain the count; they do not replace the headline. "
                 "A previous-week decline alone may be a documented calendar comparison rather than a baseline anomaly. "
                 "If a documented event affects the comparison week and original country but not the current week, "
                 "and the current count is within the baseline threshold, use no_anomaly_calendar_effect with main_driver=null.")
    if not database.is_file():
        raise FileNotFoundError(f"Snapshot database not found: {database}")
    context = "\n\n".join((ROOT / "config" / name).read_text(encoding="utf-8")
                             for name in ("metric_dictionary.yaml", "business_calendar.yaml"))
    calendar = yaml.safe_load((ROOT / "config/business_calendar.yaml").read_text(encoding="utf-8"))
    patterns = []
    if verifier_enabled and os.environ.get("DEMO_DISABLE_MEMORY") != "1":
        patterns = memory_context(ROOT / "config/approved_memory.yaml", split=split,
            snapshot_id=case["snapshot_id"], metric=target["metric"], country=target["country"],
            as_of_date=str(calendar["as_of_date"]))
        if patterns:
            context += "\n\nHuman-approved historical patterns (context, not proof for this case):\n" + "\n".join(
                "- " + pattern for pattern in patterns)
    tools = QueryTools(database, enable_cache=verifier_enabled)
    def get_revenue(country: str = "") -> dict:
        """Query overall/channel revenue in the original fixed population; country input is ignored."""
        return tools.get_revenue(target["country"] or "", target["department"] or "")

    def get_revenue_decomposition(country: str = "") -> dict:
        """Query revenue factors in the original fixed population; country input is ignored."""
        return tools.get_revenue_decomposition(target["country"] or "", target["department"] or "")

    def get_category_revenue(country: str = "") -> dict:
        """Query all category revenues, units and average unit prices in the original fixed department and country.

        Country input is ignored: the original question fixes country and department.
        Inspect revenue_delta and own price change to locate a category price drop.
        The eight-week price baseline averages weekly prices. No arguments needed.
        """
        return tools.get_category_revenue(target["country"] or "", target["department"] or "")

    def get_return_rates(dimension: str = "overall") -> dict:
        """Query return rates in the original question's fixed population.

        Args:
            dimension: overall, category, or country. Always query overall first.

        Code applies the original country, or all countries when none was asked.
        """
        return tools.get_return_rates(dimension, target["country"] or "", target["department"] or "")

    def get_sessions(country: str = "", dimension: str = "session_source") -> dict:
        """Query weekly sessions in the original fixed country; country input is ignored.

        Args:
            country: Optional; the original question's country is always used.
            dimension: session_source or browser.
        """
        return tools.get_sessions(target["country"] or "", dimension)

    def get_aov() -> dict:
        """Query average order value in the original fixed country population."""
        return tools.get_aov(target["country"] or "")

    def get_units() -> dict:
        """Query sold units in the original fixed country population."""
        return tools.get_units(target["country"] or "")

    def get_session_counts() -> dict:
        """Query total distinct sessions in the original fixed country population."""
        return tools.get_session_counts(target["country"] or "")

    def get_delivery_times(dimension: str = "overall") -> dict:
        """Query order-to-delivery days in the fixed country, overall or by distribution_center."""
        return tools.get_delivery_times(dimension, target["country"] or "")

    def get_conversion_rates(dimension: str = "overall") -> dict:
        """Query conversion and traffic in the original question's fixed population.

        Args:
            dimension: overall, session_source, or browser. Query overall and session_source first;
              use browser to localize a concentrated own-rate change.

        Code supplies sessions, purchase sessions, conversion, traffic weights,
        eight-week baselines and rate/mix effects. No country argument is needed.
        """
        return conversion_model_result(tools.get_conversion_rates(dimension, target["country"] or ""))

    def get_shipping_times(dimension: str = "overall") -> dict:
        """Query shipping days in the original fixed population.

        Args:
            dimension: overall or distribution_center. Query both, starting with overall.

        Code uses shipped item timestamps in seconds / 86400, with current,
        comparison and eight prior weekly means. No country argument is needed.
        """
        return tools.get_shipping_times(dimension, target["country"] or "")

    def get_cancel_rates(dimension: str = "overall") -> dict:
        """Query cancellation rates in the original fixed population.

        Args:
            dimension: overall or country. Query both, starting with overall.

        Code counts Cancelled orders / all orders and supplies current, comparison
        and eight prior weekly mean rates. No country argument is needed.
        """
        return tools.get_cancel_rates(dimension, target["country"] or "", target["traffic_source"] or "")

    def get_orders() -> dict:
        """Query non-cancelled order counts in the original fixed country population.

        Returns current, comparison and eight prior weekly mean counts, plus nine
        weekly counts. No arguments needed; code binds the original country.
        """
        return tools.get_orders(target["country"] or "")

    if target["metric"] == "orders":
        analysis_tools = [tools.get_schema, get_orders, get_sessions, tools.run_sql]
    elif target["metric"] == "units":
        analysis_tools = [tools.get_schema, get_units, get_sessions, tools.run_sql]
    elif target["metric"] == "aov":
        analysis_tools = [tools.get_schema, get_aov, get_revenue_decomposition, tools.run_sql]
    elif target["metric"] == "avg_delivery_days":
        analysis_tools = [tools.get_schema, get_delivery_times, tools.run_sql]
    elif target["metric"] == "cancel_rate":
        analysis_tools = [tools.get_schema, get_cancel_rates, tools.run_sql]
    elif target["metric"] == "sessions":
        analysis_tools = [tools.get_schema, get_session_counts, get_sessions, tools.run_sql]
    elif target["metric"] == "avg_ship_days":
        analysis_tools = [tools.get_schema, get_shipping_times, tools.run_sql]
    elif target["metric"] == "return_rate":
        analysis_tools = [tools.get_schema, get_return_rates, tools.run_sql]
    elif target["metric"] == "conversion_rate":
        analysis_tools = [tools.get_schema, get_conversion_rates, tools.run_sql]
    elif target["metric"] == "revenue" and target["department"]:
        analysis_tools = [tools.get_schema, tools.run_sql, get_revenue, get_revenue_decomposition, get_category_revenue, get_sessions]
    else:
        analysis_tools = [tools.get_schema, tools.run_sql, get_revenue, get_revenue_decomposition, get_category_revenue, get_sessions]
    if verifier_enabled:
        task += (" Keep model prose factual and short. Never use ranking or dominance words such as "
                 "majority, main, primary, largest, dominant, most, or sole in conclusion or hypothesis evidence. "
                 "State observed movements only; code writes ranked and numeric attribution.")
    stats = {"model_calls": 0, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0,
             "usage_available": True}
    events_log = []
    next_tool_mode = None
    started = time.perf_counter()
    output.mkdir(parents=True, exist_ok=True)

    def before_model(callback_context, llm_request):
        nonlocal next_tool_mode
        if stats["model_calls"] >= min(18, int(os.environ.get("DEMO_MODEL_CALL_LIMIT", "18"))) or stats["total_tokens"] >= min(120_000, int(os.environ.get("DEMO_TOKEN_LIMIT", "120000"))):
            raise BudgetExceeded("Model-call or observed-token budget reached.")
        stats["model_calls"] += 1
        if next_tool_mode is not None:
            llm_request.config.tool_config = types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(mode=next_tool_mode))
            next_tool_mode = None  # Apply once, then inspect the returned result.

    logged_client = LoggedLiteLLMClient(output / "requests.jsonl", api_key)
    model = LiteLlm(model=model_name, api_key=api_key, custom_llm_provider="openai",
                    llm_client=logged_client,
                    api_base="https://api.portkey.ai/v1", num_retries=0, timeout=120,
                    _skip_mcp_handler=True, max_completion_tokens=16384,
                    reasoning_effort="low", parallel_tool_calls=False,
                    response_format=output_format(yaml.safe_load((ROOT / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))["metrics"], original_question,
                                                  strict_causes=verifier_enabled),
                    allowed_openai_params=["reasoning_effort", "max_completion_tokens", "parallel_tool_calls", "response_format", "tool_choice"])
    # A provider preserves literal YAML/SQL braces (e.g. {time_column}); a plain
    # instruction string would make ADK interpret these as session placeholders.
    investigator_instruction = INSTRUCTION.replace("sole e-commerce", "e-commerce") if verifier_enabled else INSTRUCTION
    agent = Agent(name="investigator", model=model, instruction=lambda ctx: investigator_instruction + "\n\n" + context + "\n\n" + task,
                  tools=analysis_tools, before_model_callback=before_model)
    service = InMemorySessionService()
    runner = Runner(agent=agent, app_name="ecommerce_single_agent", session_service=service)
    session = await service.create_session(app_name="ecommerce_single_agent", user_id="analyst")
    verifier_runner = None
    if verifier_enabled:
        verifier_model = LiteLlm(model=model_name, api_key=api_key, custom_llm_provider="openai",
            llm_client=logged_client,
            api_base="https://api.portkey.ai/v1", num_retries=0, timeout=120,
            _skip_mcp_handler=True, max_completion_tokens=2048, reasoning_effort="low",
            response_format=REVIEW_FORMAT,
            allowed_openai_params=["reasoning_effort", "max_completion_tokens", "response_format"])
        verifier_agent = Agent(name="verifier", model=verifier_model,
                               instruction=REVIEW_INSTRUCTION, tools=[],
                               before_model_callback=before_model)
        verifier_runner = Runner(agent=verifier_agent, app_name="ecommerce_verifier", session_service=service)

    async def review_draft(draft):
        # A fresh session prevents an earlier draft or review from contaminating this review.
        verifier_session = await service.create_session(app_name="ecommerce_verifier", user_id="analyst")
        stream = verifier_runner.run_async(user_id="analyst", session_id=verifier_session.id,
            new_message=types.Content(role="user", parts=[types.Part(text=review_message(original_question, draft, tools.trace))]),
            run_config=RunConfig(max_llm_calls=2))
        response = ""
        try:
            async for event in stream:
                usage = event.usage_metadata
                if usage:
                    for field, source in (("input_tokens", "prompt_token_count"),
                                          ("output_tokens", "candidates_token_count"),
                                          ("total_tokens", "total_token_count")):
                        stats[field] += getattr(usage, source, 0) or 0
                elif event.content and event.content.role == "model":
                    stats["usage_available"] = False
                if event.is_final_response():
                    response = "\n".join(part.text for part in event.content.parts or [] if part.text and not part.thought)
        finally:
            await stream.aclose()
        review = json.loads(response.strip().removeprefix("```json").removesuffix("```").strip())
        review = validate_review(discard_completed_queries(
            review, tools.trace, {tool.__name__ for tool in analysis_tools}))
        return require_revenue_identity(review, original_question, draft, tools.trace)

    message = original_question  # No case ID, gold, injection labels or README enter the prompt.
    prediction, model_prediction, final_text, errors, status = None, None, "", [], "incomplete"
    reviews = []
    drafts = []
    try:
        if verifier_enabled:
            issue = clarification_issue(original_question, target,
                str(calendar["periods"]["current_period"]["end"]), dictionary)
            if issue:
                raise ClarificationNeeded(issue)
        async with asyncio.timeout(600):
            for attempt in range(2 if verifier_enabled else 3):
                model_prediction = None
                stream = runner.run_async(user_id="analyst", session_id=session.id,
                    new_message=types.Content(role="user", parts=[types.Part(text=message)]),
                    run_config=RunConfig(max_llm_calls=18))
                final_text = ""
                try:
                    async for event in stream:
                        usage = event.usage_metadata
                        if usage:
                            for usage_field, source in [("input_tokens", "prompt_token_count"),
                                                   ("output_tokens", "candidates_token_count"),
                                                   ("total_tokens", "total_token_count")]:
                                stats[usage_field] += getattr(usage, source, 0) or 0
                        elif event.content and event.content.role == "model":
                            stats["usage_available"] = False
                        parts = event.content.parts if event.content else []
                        for part in parts or []:
                            if part.function_call:
                                print(f"[tool] {part.function_call.name}", flush=True)
                            if part.text and not part.thought:
                                events_log.append({"author": event.author, "text": part.text,
                                                   "final": event.is_final_response()})
                        if event.is_final_response():
                            final_text = "\n".join(p.text for p in parts or [] if p.text and not p.thought)
                finally:
                    await stream.aclose()
                try:
                    model_prediction = json.loads(final_text.strip().removeprefix("```json").removesuffix("```").strip())
                    if verifier_enabled and isinstance(model_prediction, dict):
                        drafts.append(model_prediction)
                    if (verifier_enabled and target["metric"] == "sessions"
                            and not any(q.get("tool") == "get_session_counts" and q.get("ok")
                                        and q.get("rows") for q in tools.trace)
                            and tools.calls < MAX_TOOL_CALLS):
                        print("[tool] get_session_counts (required headline evidence)", flush=True)
                        count_result = tools.get_session_counts(target["country"] or "")
                        events_log.append({"required_evidence_query": "get_session_counts",
                                           "ok": count_result.get("ok", False)})
                    if (verifier_enabled and target["metric"] == "revenue"
                            and revenue_identity_question(original_question)
                            and not any(q.get("tool") == "get_revenue_decomposition" and q.get("ok")
                                        and q.get("rows") for q in tools.trace)
                            and tools.calls < MAX_TOOL_CALLS):
                        print("[tool] get_revenue_decomposition (required identity evidence)", flush=True)
                        identity_result = tools.get_revenue_decomposition(target["country"] or "", target["department"] or "")
                        events_log.append({"required_evidence_query": "get_revenue_decomposition",
                                           "ok": identity_result.get("ok", False)})
                    # Complete a required evidence branch within the shared budget before
                    # review. This is a recorded, read-only tool call, never a gold lookup.
                    if (verifier_enabled and target["metric"] == "revenue"
                            and observed_price_factor(tools.trace, dictionary)
                            and not any(q.get("tool") == "get_category_revenue" and q.get("ok")
                                        and q.get("rows") for q in tools.trace)
                            and tools.calls < MAX_TOOL_CALLS):
                        print("[tool] get_category_revenue (required price evidence)", flush=True)
                        category_result = tools.get_category_revenue(target["country"] or "", target["department"] or "")
                        events_log.append({"required_evidence_query": "get_category_revenue",
                                           "ok": category_result.get("ok", False)})
                    if model_prediction.get("metric") == "revenue" and not any(
                            q.get("tool") == "get_revenue" and q.get("ok") and q.get("rows") for q in tools.trace):
                        raise ValueError("Missing validated revenue evidence. Call get_revenue(country) now for the original "
                                         "country; code supplies both overall and channel eight-week means. Do not rewrite revenue SQL.")
                    prediction = bind_headline_values(model_prediction, tools.trace)
                    errors = check_prediction(prediction, tools.trace, original_question)
                    report_check = check_report(original_question, "draft", prediction, tools.trace, calendar, dictionary,
                                                method="multi_agent" if verifier_enabled else "single_agent")
                    errors += [error for error in report_check["errors"] if error not in errors]
                except (ValueError, TypeError) as error:
                    errors = [f"Invalid final JSON: {error}"]
                review = None
                if verifier_enabled and isinstance(model_prediction, dict):
                    review = await review_draft(model_prediction)
                    reviews.append(review)
                    events_log.append({"verifier_review": review})
                    if review["decision"] == "revise":
                        errors += ["Verifier: " + issue for issue in review["issues"]]
                if not errors:
                    status = "completed"
                    break
                message = task + "\n\nProgrammatic checks failed: " + "; ".join(errors) + ". Correct the JSON using your query evidence; query again only if needed."
                headline_check = next((q["headline_check"] for q in reversed(tools.trace)
                                       if q.get("ok") and q.get("headline_check")), None)
                if headline_check:
                    message += (f"\nVerified target {headline_check['metric']} change versus eight-week mean: {headline_check['change_vs_eight_week_mean']:+.2%}; "
                                f"anomaly_exists must be {str(headline_check['anomaly_exists']).lower()}. "
                                "This is independent of whether the traffic hypothesis is rejected. Keep the target metric fixed.")
                revenue = next((q for q in reversed(tools.trace) if q.get("tool") == "get_revenue" and q.get("ok") and q.get("rows")), None)
                category_counterevidence = category_price_feedback(original_question, model_prediction or {}, tools.trace, dictionary)
                if category_counterevidence and category_counterevidence not in errors:
                    message += "\n" + category_counterevidence
                if target["metric"] == "revenue" and revenue and (model_prediction or {}).get("anomaly_exists") is True and not category_counterevidence:
                    rows = revenue["rows"]
                    choose = max if sum(row["revenue_delta"] for row in rows) > 0 else min
                    leader = choose(rows, key=lambda row: row["revenue_delta"])
                    message += (f"\nFor channel attribution, existing revenue_delta selects traffic_source={leader['traffic_source']!r}. "
                                "This channel projection does not replace a supported browser or basket mechanism. "
                                "Test the user's hypothesis channel separately; do not substitute it for the overall revenue driver.")
                direction = "" if category_counterevidence else channel_traffic_feedback(model_prediction or {}, tools.trace, dictionary)
                if direction and direction not in errors:
                    message += "\n" + direction
                return_category = next((q for q in reversed(tools.trace) if q.get("tool") == "get_return_rates"
                                        and q.get("dimension") == "category" and q.get("dominant_member")), None)
                if target["metric"] == "return_rate" and return_category:
                    message += (f"\nSaved category rate/mix effect member: {return_category['dominant_member']}. "
                                "Keep metric=return_rate and the original overall scope; describe observed return behavior only.")
                conversion = next((q for q in reversed(tools.trace) if q.get("tool") == "get_conversion_rates"
                                   and q.get("dimension") == "session_source" and q.get("dominant_member")), None)
                if target["metric"] == "conversion_rate" and conversion:
                    message += (f"\nSaved conversion evidence: mechanism={conversion['mechanism']}, "
                                f"session_source={conversion['dominant_member']}, own_rate_declines={conversion['own_rate_declines']}. "
                                "Keep the original metric and overall population. Use these existing results; code fills all numeric report facts.")
                decomposition = next((q for q in reversed(tools.trace) if q.get("tool") == "get_revenue_decomposition"
                                      and q.get("factor_changes")), None)
                if decomposition:
                    message += "\nSaved revenue identity factor changes: " + "; ".join(
                        f"{name} {change:+.2%}" for name, change in decomposition["factor_changes"].items())
                    message += (". These are supporting arithmetic facts, not a required cause or driver dimension. "
                                "Orders can change because of traffic or conversion; retain the channel/browser driver "
                                "supported by session evidence. Decomposition does not supply missing browser evidence. "
                                "Use a component driver only for an observed basket-size or price mechanism.")
                browser_summary = next((q.get("period_summary") for q in reversed(tools.trace)
                                        if q.get("tool") == "get_sessions" and q.get("ok") and q.get("period_summary")
                                        and "browser" in q["period_summary"][0]), None)
                if browser_summary:
                    comparisons = [f"{row['browser']}: sessions {row['sessions_change_vs_baseline']:+.2%} versus baseline; "
                                   f"conversion {row['baseline_conversion_rate']:.2%} -> {row['current_conversion_rate']:.2%} "
                                   f"({row['conversion_rate_change_vs_baseline']:+.2%} relative)"
                                   for row in browser_summary if all(row.get(key) is not None for key in
                                   ("sessions_change_vs_baseline", "baseline_conversion_rate", "current_conversion_rate", "conversion_rate_change_vs_baseline"))]
                    message += "\nAlready queried browser comparisons: " + "; ".join(comparisons) + ". Read these observed values before choosing the mechanism and hypothesis verdict. "
                    message += "Return corrected JSON directly using existing data. Keep prose short: only observed sessions/conversion movements, without channel ranking, contribution or calendar claims."
                    message += " Update root_cause_type AND both main_driver fields to match the corrected explanation: browser conversion loss is funnel_conversion_drop with dimension=browser and the observed browser name. Do not keep an old traffic/channel label after changing the explanation."
                required_queries = missing_query_actions(model_prediction or {"metric": target["metric"]}, tools.trace, original_question)
                if review:
                    names = {q.get("tool") for q in tools.trace if q.get("ok") and q.get("rows")}
                    available = {tool.__name__ for tool in analysis_tools}
                    for name in review["required_queries"]:
                        if name not in names and name in available:
                            args = "()" if target["department"] or name not in ("get_revenue", "get_revenue_decomposition", "get_sessions") else "(country)"
                            required_queries.append(name + args)
                    required_queries = list(dict.fromkeys(required_queries))
                next_tool_mode = revision_tool_mode(required_queries, tools.calls)
                if next_tool_mode == "ANY":
                    message += " Required missing query results: " + "; ".join(required_queries) + ". Use the original question population."
                else:
                    message += (" No required query result is missing or the tool budget is exhausted. "
                                "Revise only the JSON/text using the existing results; tool calls are disabled for this revision.")
                if verifier_enabled:
                    feedback = [f"ORIGINAL QUESTION: {original_question}",
                                "Make one focused revision to the JSON. Address every issue below:",
                                *["- " + error for error in errors]]
                    if headline_check:
                        feedback.append(f"Verified overall {headline_check['metric']} change versus the eight-week mean: "
                                        f"{headline_check['change_vs_eight_week_mean']:+.2%}; "
                                        f"anomaly_exists={str(headline_check['anomaly_exists']).lower()}.")
                        if not headline_check["anomaly_exists"]:
                            expected_no_anomaly = "no_anomaly"
                            if target["metric"] in ("orders", "sessions"):
                                events = calendar_context(tools.trace, calendar, target["metric"])["matched_events"]
                                prior_event = any("comparison_period" in e["overlapping_periods"] and
                                                  "current_period" not in e["overlapping_periods"] for e in events)
                                current_orders = (prediction or model_prediction or {}).get("current_period_value")
                                comparison_orders = (prediction or model_prediction or {}).get("comparison_period_value")
                                if prior_event and current_orders is not None and comparison_orders is not None and current_orders < comparison_orders:
                                    expected_no_anomaly = "no_anomaly_calendar_effect"
                            feedback.append(f"This is NOT an anomaly. Set root_cause_type='{expected_no_anomaly}' and "
                                            "main_driver=null. Do not attribute the overall change to any channel "
                                            "or compare channel importance. Test the user's named-channel concern "
                                            "separately against that channel's own baseline.")
                    if decomposition and decomposition.get("factor_changes"):
                        factors = decomposition["factor_changes"]
                        observed = selected_revenue_component(decomposition, headline_check)
                        mapped_cause = {"units_per_order": "aov_drop_basket_size", "avg_unit_price": "price_drop"}.get(observed)
                        feedback.append("Saved revenue decomposition: " + "; ".join(
                            f"{name}={change:+.2%}" for name, change in factors.items()) +
                            f". Largest same-direction component: {observed}. " +
                            ("For a basket-size mechanism, use main_driver.dimension='revenue_decomposition' "
                             "and main_driver.value='units_per_order'." if observed == "units_per_order" else
                             "For a price mechanism, inspect the queried category revenue, units and price: "
                             "use the affected category as main_driver when its own price loss is concentrated. "
                             "The decomposition factor is arithmetic evidence, not that category."))
                        if mapped_cause:
                            feedback.append(f"For this observed component, the categorical root_cause_type is "
                                            f"'{mapped_cause}', not '{observed}'. Keep the cause type and "
                                            "main_driver.value as separate fields.")
                    category_query = next((q for q in reversed(tools.trace)
                                           if q.get("tool") == "get_category_revenue" and q.get("ok")
                                           and q.get("rows")), None)
                    if observed_price_factor(tools.trace, dictionary) and category_query:
                        rows = category_query["rows"]
                        total_delta = sum(row["revenue_delta"] for row in rows)
                        leader = (min if total_delta < 0 else max)(rows, key=lambda row: row["revenue_delta"])
                        feedback.append(
                            f"Saved category evidence: {leader['category']!r}, revenue_delta={leader['revenue_delta']:.2f}, "
                            f"units_change={leader.get('units_change_vs_baseline')}, "
                            f"own_price_change={leader.get('price_change_vs_baseline')}. "
                            "If this is a concentrated price loss with near-stable units, set "
                            f"main_driver.dimension='category', main_driver.value={leader['category']!r}.")
                    if target["metric"] == "revenue":
                        feedback.append("In model prose, do not say a component accounts for the majority, is "
                                        "the primary/main/largest driver, or compare its importance. "
                                        "State only that units per order or unit price changed as observed; "
                                        "code writes the quantitative contribution.")
                    if next_tool_mode == "ANY":
                        feedback.append("Run the missing query before answering: " + "; ".join(required_queries))
                    else:
                        feedback.append("Use only the saved query results; no more tool calls are needed.")
                    message = "\n".join(feedback)
                events_log.append({"code_feedback": message, "required_queries": required_queries,
                                   "revision_tool_mode": next_tool_mode})
                if attempt < (1 if verifier_enabled else 2):
                    print("[check] Revision requested from the same investigator.", flush=True)
            if errors:
                status = "failed_checks"
    except ClarificationNeeded as error:
        status = "needs_clarification"
        errors = [str(error)]
    except Exception as error:
        status = "stopped"
        errors = [f"{type(error).__name__}: {str(error).replace(api_key, '[REDACTED]')}"]
    finally:
        tools.close()
        stats.update(tool_calls=tools.calls, max_tool_calls=MAX_TOOL_CALLS,
                     seconds=round(time.perf_counter() - started, 2))
        result = {"case_id": case_id, "snapshot_id": case["snapshot_id"], "question": case["question"], "split": split,
                  "model": model_name, "status": status, "checks": errors, "stats": stats, "question_target": target,
                  "prediction": prediction, "model_prediction": model_prediction, "final_text": final_text,
                  "packages": {p: version(p) for p in ("google-adk", "litellm", "duckdb", "sqlglot")}}
        if verifier_enabled:
            result["method"] = "multi_agent"
            result["verifier_reviews"] = reviews
            state = investigation_state(original_question, target, tools.trace, drafts, reviews, stats,
                                        status, errors, events_log, patterns)
            (output / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if status != "completed":
                (output / "handoff.md").write_text(handoff_report(state), encoding="utf-8")
        facts = report_facts(prediction, tools.trace, calendar, dictionary) if prediction else []
        (output / "report_facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if verifier_enabled and (chart := render_summary_chart(facts)):
            (output / "chart.svg").write_text(chart, encoding="utf-8")
        report_check = check_report(original_question, status, prediction, tools.trace, calendar, dictionary,
                                    method="multi_agent" if verifier_enabled else "single_agent")
        report = render_report(case["question"], status, prediction or {}, facts, errors, report_check["statements"],
                               trace=tools.trace, method="multi_agent" if verifier_enabled else "single_agent")
        (output / "report.md").write_text(report.replace(api_key, "[REDACTED]"), encoding="utf-8")
        report_check = check_report(original_question, status, prediction, tools.trace, calendar, dictionary,
                                    report_text=report, runtime_errors=errors,
                                    method="multi_agent" if verifier_enabled else "single_agent")
        result["report_consistency_passed"] = report_check["passed"]
        if (verifier_enabled and status == "completed" and report_check["passed"]
                and split == "train" and os.environ.get("DEMO_DISABLE_MEMORY") != "1"):
            try:
                append_history(ROOT / "runs/memory/train.jsonl", case_id=case_id,
                    snapshot_id=case["snapshot_id"], target=target,
                    prediction=prediction or {}, trace=tools.trace)
            except OSError as error:
                result["memory_write_error"] = str(error)
            try:
                candidate = create_candidate(ROOT / "runs/memory/candidates", case_id=case_id,
                    snapshot_id=case["snapshot_id"], question=original_question, target=target,
                    prediction=prediction or {}, trace=tools.trace, source_run=output,
                    as_of_date=str(calendar["as_of_date"]))
                result["memory_candidate_id"] = candidate["id"]
            except OSError as error:
                result["memory_write_error"] = str(error)
        view = report_view(prediction, tools.trace) if prediction else {}
        result["report_prose"] = {"conclusion": view.get("conclusion", ""),
                                  "hypothesis_evidence": view.get("hypothesis_check", {}).get("evidence", ""),
                                  "uncertainty": view.get("uncertainty", "")}
        result["model_prose_checks"] = explanation_errors(prediction) if prediction else []
        for name, value in [("result.json", result), ("queries.json", tools.trace), ("events.json", events_log),
                            ("report_check.json", report_check)]:
            (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str).replace(api_key, "[REDACTED]") + "\n", encoding="utf-8")
    print(json.dumps({"status": status, **stats, "output": str(output)}, ensure_ascii=False))
    if errors:
        print("\n".join(errors))
    return 0 if status == "completed" else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", default="C06")
    parser.add_argument("--split", choices=("train", "test"), default="train")
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    database = args.database or ROOT / f"snap{args.case[1:]}.duckdb"
    output = args.output or ROOT / "runs" / args.case / uuid4().hex[:8]
    raise SystemExit(asyncio.run(investigate(args.case, database.resolve(), output.resolve(), split=args.split)))
