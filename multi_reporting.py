"""Bind two-agent report numbers and units to query evidence; the model supplies prose."""
import math
import re
from datetime import date, timedelta
from pathlib import Path

import sqlglot
from sqlglot import exp
import yaml


HEADLINE = {"current_period_value": "current_value",
            "comparison_period_value": "comparison_value", "baseline_8p_mean": "baseline_8p_mean"}


def explicit_hypothesis(question):
    """Keep the user's final explicit question, rather than a discovered cause."""
    parts = re.split(r"(?<=[.!?])\s+", question.strip())
    last = parts[-1]
    if not last.endswith("?") or last.lower().startswith("why "):
        return ""
    if re.fullmatch(r"(?:is something (?:broken|wrong|off)|what happened|is (?:this|it) (?:an? )?anomaly)\?", last, re.I):
        return ""
    if (re.search(r"\b(?:anomal\w*|abnormal)\b", last, re.I)
            and not re.search(r"\b(?:caus\w*|due|responsible|driv\w*|because)\b", last, re.I)):
        return ""
    return last


def traffic_loss_question(question):
    return bool(re.search(r"\b(?:lose|lost|drop\w*|declin\w*|decreas\w*)\s+(?:in\s+)?traffic\b|\btraffic\s+(?:loss|drop\w*|declin\w*|decreas\w*)\b", question, re.I))


def orders_stable_question(question):
    return bool(re.search(r"\borders?(?:\s+(?:count|volume))?\s+"
                          r"(?:(?:looks?|seems?|remains?|stays?|is|are|was|were)\s+)*"
                          r"(?:(?:about|roughly|approximately|essentially)\s+)?(?:the\s+)?(?:same|stable|steady|unchanged)\b", question, re.I))


def named_channel_hypothesis(question, trace, dictionary):
    """Test a named revenue-channel concern against its own observed baseline."""
    hypothesis = explicit_hypothesis(question)
    mapping = dictionary["glossary"]["channels"]["mapping"]
    labels = {label: name for name, source in mapping.items() for label in (name, source)}
    labels.update({alias: columns["users.traffic_source"] for alias, columns in
                   dictionary["glossary"]["channels"].get("aliases", {}).items() if columns.get("users.traffic_source") in mapping})
    names = sorted({name for label, name in labels.items()
                    if re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", hypothesis, re.I)})
    growth = bool(re.search(r"\btraffic\b.*\b(grow\w*|increas\w*|rose|rise\w*)\b", hypothesis, re.I))
    problem = bool(re.search(r"\b(wrong|problems?|issues?|broken|fail\w*|outage)\b", hypothesis, re.I))
    decline = bool(re.search(r"\b(drop\w*|declin\w*|decreas\w*|fell|fallen|lower)\b", hypothesis, re.I))
    if len(names) != 1 or not (growth or problem or decline):
        return None
    name, source = names[0], mapping[names[0]]
    sessions = next((row for q in reversed(trace) if q.get("tool") == "get_sessions" and q.get("ok")
                     for row in q.get("period_summary", []) if row.get("session_source") == source), None)
    revenue = next((row for q in reversed(trace) if q.get("tool") == "get_revenue" and q.get("ok")
                    for row in q.get("rows", []) if row.get("traffic_source") == name), None)
    if sessions is None:
        return {"required_query": "get_sessions(country, dimension='session_source')", "channel": name}
    if revenue is None:
        return {"required_query": "get_revenue(country)", "channel": name}
    changes = {"sessions": sessions["sessions_change_vs_baseline"],
               "conversion": sessions["conversion_rate_change_vs_baseline"],
               "revenue": revenue["current_revenue"] / revenue["baseline_revenue"] - 1}
    threshold = dictionary["anomaly_definition"]["threshold"]
    if growth:
        supported = changes["sessions"] > threshold
    elif decline and not problem:
        measure = "sessions" if re.search(r"\b(traffic|sessions|visits)\b", hypothesis, re.I) else "revenue"
        supported = changes[measure] < -threshold
    else:
        supported = any(value < -threshold for value in changes.values())
    return {"channel": name, "changes": changes, "verdict": "supported" if supported else "rejected"}


def category_price_feedback(question, prediction, trace, dictionary):
    """Return observed counterevidence to a channel claim; never edit model decisions."""
    if (prediction.get("metric") != "revenue" or prediction.get("anomaly_exists") is not True
            or prediction.get("root_cause_type") not in ("channel_traffic_drop", "channel_traffic_spike")):
        return ""
    target = question_target(question, dictionary)
    if not target["department"]:
        return ""
    categories = next((q for q in reversed(trace) if q.get("tool") == "get_category_revenue"
                       and q.get("ok") and q.get("rows") and q.get("scope_department") == target["department"]
                       and q.get("scope_country") == target["country"]), None)
    if not categories:
        return ""
    rows = categories["rows"]
    delta = sum(row["revenue_delta"] for row in rows)
    leader = min(rows, key=lambda row: row["revenue_delta"])
    threshold = dictionary["anomaly_definition"]["threshold"]
    if (delta >= 0 or leader["revenue_delta"] / delta < .5 or leader["baseline_price_weeks"] != 8
            or leader["price_change_vs_baseline"] is None or leader["price_change_vs_baseline"] >= -threshold
            or leader["units_change_vs_baseline"] is None or abs(leader["units_change_vs_baseline"]) > threshold):
        return ""
    source = dictionary["glossary"]["channels"]["mapping"].get((prediction.get("main_driver") or {}).get("value"))
    session_change = next((row.get("sessions_change_vs_baseline") for q in reversed(trace)
                           if q.get("tool") == "get_sessions" and q.get("ok") and q.get("scope_country") == target["country"]
                           for row in q.get("period_summary", []) if row.get("session_source") == source), None)
    if session_change is not None and ((prediction["root_cause_type"] == "channel_traffic_drop" and session_change < -threshold)
            or (prediction["root_cause_type"] == "channel_traffic_spike" and session_change > threshold)):
        return ""  # A corroborated traffic mechanism is not replaced by a price projection.
    return (f"Category price counterevidence in the original department {target['department']!r}: "
            f"category={leader['category']!r} has revenue_delta={leader['revenue_delta']:.2f}, "
            f"{leader['revenue_delta'] / delta:.2%} of the net revenue shortfall; "
            f"its units changed {leader['units_change_vs_baseline']:+.2%} but own unit price changed {leader['price_change_vs_baseline']:+.2%} "
            "against eight prior weeks. A channel revenue shortfall alone does not establish traffic loss. "
            "Re-evaluate root_cause_type and BOTH main_driver fields using these existing results: "
            f"they support price_drop with dimension='category', value={leader['category']!r}; "
            "keep revenue decomposition as mechanism evidence. Return corrected JSON; code does not overwrite your judgment.")


def observed_price_factor(trace, dictionary):
    """Whether the queried revenue identity points to an anomalous unit-price loss."""
    decomposition = next((q for q in reversed(trace) if q.get("tool") == "get_revenue_decomposition"
                          and q.get("ok") and q.get("factor_changes")), None)
    if decomposition is None:
        return False
    changes = decomposition["factor_changes"]
    price = changes.get("avg_unit_price")
    return (decomposition.get("dominant_component") == "avg_unit_price"
            and price is not None and price < -dictionary["anomaly_definition"]["threshold"])


def revenue_evidence_errors(question, prediction, trace, dictionary):
    if prediction.get("metric") != "revenue":
        return []
    errors = []
    counterevidence = category_price_feedback(question, prediction, trace, dictionary)
    if counterevidence:
        errors.append(counterevidence)
    target = question_target(question, dictionary)
    if target["department"]:
        revenue = [q for q in trace if q.get("tool") in ("get_revenue", "get_revenue_decomposition", "get_category_revenue") and q.get("ok") and q.get("rows")]
        if not any(q["tool"] == "get_revenue" for q in revenue):
            errors.append("Missing fixed-department headline evidence. Call get_revenue() in the original question population.")
        if any(q.get("scope_department") != target["department"] or q.get("scope_country") != target["country"] for q in revenue):
            errors.append(f"Revenue evidence must keep the original department={target['department']!r} and country={target['country']!r}; use the fixed-population tools.")
        categories = next((q for q in reversed(revenue) if q["tool"] == "get_category_revenue"), None)
        overall = next((q for q in reversed(revenue) if q["tool"] == "get_revenue"), None)
        decomposition = next((q for q in reversed(revenue) if q["tool"] == "get_revenue_decomposition" and q.get("period_summary")), None)
        if categories is None:
            errors.append("Missing same-population category revenue/units/price evidence. Call get_category_revenue() before finalizing departmental revenue attribution.")
        else:
            rows = categories["rows"]
            if overall and any(not math.isclose(sum(row[f"{period}_revenue"] for row in rows), overall["rows"][0][field], rel_tol=1e-6, abs_tol=1e-6)
                    for period, field in (("current", "current_value"), ("comparison", "comparison_value"), ("baseline", "baseline_8p_mean"))):
                errors.append("Category revenues must reconcile with the original department headline in all three periods.")
            if decomposition and any(not math.isclose(sum(row[f"{period}_units"] for row in rows), decomposition["period_summary"]["units"][period], rel_tol=1e-6, abs_tol=1e-6)
                    for period in ("current", "comparison", "baseline")):
                errors.append("Category units must reconcile with the original department revenue decomposition.")
            if prediction.get("anomaly_exists") is True and prediction.get("root_cause_type") == "price_drop":
                driver = prediction.get("main_driver") or {}
                delta = sum(row["revenue_delta"] for row in rows)
                leader = (min if delta < 0 else max)(rows, key=lambda row: row["revenue_delta"])
                if driver.get("dimension") != "category" or driver.get("value") != leader["category"]:
                    errors.append(f"Departmental price attribution needs the observed category with the largest same-direction revenue_delta: category={leader['category']!r}. "
                                  "Use main_driver.dimension='category'; the revenue identity component remains mechanism evidence.")
                member = next((row for row in rows if driver.get("dimension") == "category" and row["category"] == driver.get("value")), None)
                if member and (member["baseline_price_weeks"] != 8 or member["price_change_vs_baseline"] is None
                               or member["price_change_vs_baseline"] >= -dictionary["anomaly_definition"]["threshold"]):
                    errors.append("The selected category must show an own-unit-price decline beyond the threshold against eight observed prior weekly prices; revise the mechanism/member using existing results.")
    if prediction.get("anomaly_exists") is True and not target["department"] and observed_price_factor(trace, dictionary):
        categories = next((q for q in reversed(trace) if q.get("tool") == "get_category_revenue"
                           and q.get("ok") and q.get("rows") and q.get("scope_country") == target["country"]), None)
        if categories is None:
            errors.append("A price-drop explanation needs category revenue and unit-price evidence. Call get_category_revenue() in the original population.")
        else:
            rows = categories["rows"]
            total_delta = sum(row["revenue_delta"] for row in rows)
            leader = (min if total_delta < 0 else max)(rows, key=lambda row: row["revenue_delta"])
            price_change = leader.get("price_change_vs_baseline")
            units_change = leader.get("units_change_vs_baseline")
            concentrated = (total_delta != 0 and leader["revenue_delta"] / total_delta >= .5
                            and price_change is not None and price_change < -dictionary["anomaly_definition"]["threshold"]
                            and units_change is not None and abs(units_change) <= dictionary["anomaly_definition"]["threshold"])
            if concentrated and (prediction.get("root_cause_type") != "price_drop" or
                                 prediction.get("main_driver") != {"dimension": "category", "value": leader["category"]}):
                errors.append(f"The queried unit-price decline is concentrated in category={leader['category']!r}; use root_cause_type='price_drop' and that category as main_driver. Revenue decomposition remains mechanism evidence.")
    if (orders_stable_question(question) or target["department"]) and not any(q.get("tool") == "get_revenue_decomposition"
            and q.get("ok") and q.get("rows") for q in trace):
        call = "get_revenue_decomposition()" if target["department"] else "get_revenue_decomposition(country)"
        errors.append("Missing revenue-component evidence for the original question population: "
                      f"call {call} for the original population before selecting the mechanism. "
                      "Use orders, units_per_order and avg_unit_price as evidence; do not assign a cause merely from a channel projection.")
    driver = prediction.get("main_driver") or {}
    if driver.get("dimension") == "session_source":
        errors.append("Revenue channel attribution uses main_driver.dimension='traffic_source' and the observed revenue label "
                      "(for example Search); session_source labels such as Adwords are supporting session evidence, not revenue drivers.")
    hypothesis = prediction.get("hypothesis_check", {})
    original = explicit_hypothesis(question)
    if original and hypothesis.get("hypothesis") != original:
        errors.append(f"Keep the original hypothesis exactly: {original!r}. Test it separately from the overall revenue main driver.")
    expected = named_channel_hypothesis(question, trace, dictionary)
    if expected:
        if expected.get("required_query"):
            errors.append(f"Missing named-channel hypothesis evidence for {expected['channel']!r}: call {expected['required_query']}.")
        elif hypothesis.get("verdict") != expected["verdict"]:
            facts = "; ".join(f"{key} {value:+.2%}" for key, value in expected["changes"].items())
            errors.append(f"The original hypothesis about {expected['channel']!r} must be {expected['verdict']!r}: own-baseline changes are {facts}. "
                          "Use the dictionary threshold; a small decline alone is not a channel problem. Do not replace the overall revenue driver with the hypothesis channel.")
    return errors


def question_target(question, dictionary):
    """Resolve the question's metric and explicit population filters."""
    aliases = {key: key for key in dictionary["metrics"]}
    aliases.update({key.replace("_", " "): key for key in dictionary["metrics"]})
    for words, metric in dictionary.get("glossary", {}).get("metrics", {}).items():
        if metric in dictionary["metrics"]:
            aliases.update({word.strip(): metric for word in words.split(" / ")})
    def metric_in(text):
        # Interpret the operation on an order before the generic noun "orders".
        for pattern, key in (
            (r"\b(?:deliver\w*|delivery)\b.{0,35}\b(?:time|days?|longer|slow\w*|delay\w*)\b", "avg_delivery_days"),
            (r"\b(?:ship\w*|shipping)\b.{0,35}\b(?:time|days?|longer|slow\w*|delay\w*)\b", "avg_ship_days"),
            (r"\b(?:longer\s+to\s+ship|shipping\s+got\s+slower)\b", "avg_ship_days"),
            (r"\b(?:cancelled|canceled)\s+orders?\b|\borders?\b.{0,24}\b(?:cancelled|canceled)\b", "cancel_rate"),
            (r"\breturns?\b.{0,35}\b(?:went\s+up|rose|rise|risen|increas\w*|jump\w*)\b", "return_rate"),
        ):
            if re.search(pattern, text, re.I):
                return key
        matches = [(match.start(), -len(word), key) for word, key in aliases.items()
                   if (match := re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text, re.I))]
        return min(matches)[2] if matches else None

    clauses = re.split(r"(?<=[.!?])\s+", question.strip())
    target_clause = next((part for part in clauses if metric_in(part)), question)
    metric = metric_in(target_clause)
    countries = {}
    for words, country in dictionary.get("glossary", {}).get("countries", {}).get("aliases", {}).items():
        countries[country] = country
        countries.update({word.strip(): country for word in words.split(" / ")})
    departments = {}
    for words, department in dictionary.get("glossary", {}).get("departments", {}).items():
        departments[department] = department
        departments.update({word.strip(): department for word in words.split(" / ")})
    department_matches = [(match.start(), department) for word, department in departments.items()
                          if (match := re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", target_clause, re.I))]
    # A named country in a separate causal hypothesis is a candidate driver,
    # while "site-wide/overall/total <metric>" explicitly fixes the population.
    overall = bool(re.search(r"\b(?:site-wide|overall)\b", question, re.I)
                   or re.search(r"\btotal\s+(?:revenue|sales|orders?|return\s+rate|conversion\s+rate|sessions|traffic)\b", question, re.I))
    scoped_country = [(match.start(), country) for word, country in countries.items()
                      if (match := re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", target_clause,
                                             0 if word == "US" else re.I))]
    channel_names = {name: name for name in dictionary["glossary"]["channels"]["mapping"]}
    channel_names.update({"Google": "Search", "Adwords": "Search", "YouTube": "Display"})
    channel_matches = [(match.start(), channel) for word, channel in channel_names.items()
                       if (match := re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", target_clause, re.I))]
    channel_scope = (min(channel_matches)[1] if channel_matches and
                     re.search(r"\b(channel|source)\b", target_clause, re.I) else None)
    return {"metric": metric, "country": None if overall else min(scoped_country)[1] if scoped_country else None,
            "department": min(department_matches)[1] if department_matches else None,
            "traffic_source": channel_scope}


def headline_query(trace, metric=None):
    trace = [q for q in trace if (metric in (None, "revenue") or q.get("tool") != "get_revenue")
             and (metric is None or q.get("metric", metric) == metric)]
    validated = [q for q in trace if q.get("ok") and q.get("rows") and (
        (q.get("tool") == "get_revenue" and metric in (None, "revenue")) or
        (q.get("tool") == "get_return_rates" and q.get("dimension") == "overall" and metric in (None, "return_rate")) or
        (q.get("tool") == "get_conversion_rates" and q.get("dimension") == "overall" and metric in (None, "conversion_rate")) or
        (q.get("tool") == "get_shipping_times" and q.get("dimension") == "overall" and metric in (None, "avg_ship_days")) or
        (q.get("tool") == "get_delivery_times" and q.get("dimension") == "overall" and metric in (None, "avg_delivery_days")) or
        (q.get("tool") == "get_aov" and metric in (None, "aov")) or
        (q.get("tool") == "get_units" and metric in (None, "units")) or
        (q.get("tool") == "get_session_counts" and metric in (None, "sessions")) or
        (q.get("tool") == "get_cancel_rates" and q.get("dimension") == "overall" and metric in (None, "cancel_rate")) or
        (q.get("tool") == "get_orders" and metric in (None, "orders")))]
    if validated:
        return validated[-1], HEADLINE
    # Prefer canonical overall columns before falling back to revenue aliases.
    for current in ("current_value", "current_revenue"):
        for comparison in ("comparison_value", "comparison_revenue"):
            columns = {**HEADLINE, "current_period_value": current, "comparison_period_value": comparison}
            query = next((q for q in reversed(trace) if q.get("ok") and q.get("rows")
                          and all(set(columns.values()) <= row.keys() for row in q["rows"])), None)
            if query is not None:
                return query, columns
    # Separate scalar queries are also valid; keep each value's original source.
    values, sources = {}, {}
    revenue_alias_used = False
    for target, canonical in HEADLINE.items():
        aliases = {"current_value": ("current_value", "current_revenue"),
                   "comparison_value": ("comparison_value", "comparison_revenue")}.get(canonical, (canonical,))
        for alias in aliases:
            query = next((q for q in reversed(trace) if q.get("ok") and len(q.get("rows", [])) == 1
                          and set(q["rows"][0]) == {alias}), None)
            if query is not None:
                values[canonical] = query["rows"][0][alias]
                sources[target] = query["evidence_id"]
                revenue_alias_used |= alias.endswith("_revenue")
                break
    if len(values) == len(HEADLINE):
        return {"rows": [values], "evidence_id": "/".join(dict.fromkeys(sources.values())),
                "headline_sources": sources, "revenue_alias_used": revenue_alias_used}, HEADLINE
    return None, HEADLINE


def bind_headline_values(prediction, trace):
    driver = prediction.get("main_driver") or {}
    if (prediction.get("metric") in ("revenue", "orders", "units")
            and prediction.get("root_cause_type") in ("channel_traffic_drop", "channel_traffic_spike")
            and driver.get("dimension") in ("traffic_source", "session_source")):
        dictionary = yaml.safe_load((Path(__file__).resolve().parent / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))
        reverse = {session: acquisition for acquisition, session in dictionary["glossary"]["channels"]["mapping"].items()}
        canonical = reverse.get(driver.get("value"), driver.get("value"))
        prediction = {**prediction, "main_driver": {"dimension": "traffic_source", "value": canonical}}
    if prediction.get("metric") == "orders" and not any(q.get("tool") == "get_orders" and q.get("ok") and q.get("rows") for q in trace):
        raise ValueError("Missing original-population order-count evidence. Call get_orders() for current/comparison/eight-week non-cancelled orders before explaining the result.")
    if prediction.get("metric") == "sessions" and not any(q.get("tool") == "get_session_counts" and q.get("ok") and q.get("rows") for q in trace):
        raise ValueError("Missing original-population session-count evidence. Call get_session_counts() before explaining traffic.")
    if prediction.get("metric") == "cancel_rate" and not any(q.get("tool") == "get_cancel_rates"
            and q.get("ok") and q.get("rows") and q.get("dimension") == "overall" for q in trace):
        raise ValueError("Missing overall order cancellation-rate evidence. Call get_cancel_rates(dimension='overall') for the original population; code supplies current/comparison/eight-week rates.")
    if prediction.get("metric") == "avg_ship_days" and not any(q.get("tool") == "get_shipping_times"
            and q.get("ok") and q.get("rows") and q.get("dimension") == "overall" for q in trace):
        raise ValueError("Missing overall shipping-time evidence. Call get_shipping_times(dimension='overall') for the original population; code supplies current/comparison/eight-week means in days.")
    for metric, tool in (("avg_delivery_days", "get_delivery_times"), ("aov", "get_aov"), ("units", "get_units")):
        if prediction.get("metric") == metric and not any(q.get("tool") == tool and q.get("ok")
                and q.get("rows") and q.get("dimension") == "overall" for q in trace):
            raise ValueError(f"Missing original-population {metric} headline evidence. Call {tool}() before explaining the result.")
    if prediction.get("metric") == "conversion_rate" and not any(q.get("tool") == "get_conversion_rates"
            and q.get("ok") and q.get("rows") and q.get("dimension") == "overall" for q in trace):
        raise ValueError("Missing overall conversion-rate evidence. Call get_conversion_rates(dimension='overall') "
                         "for the original population; do not use revenue or a country/channel slice.")
    if prediction.get("metric") == "return_rate" and not any(q.get("tool") == "get_return_rates"
            and q.get("ok") and q.get("rows") and q.get("dimension") == "overall" for q in trace):
        raise ValueError("Missing overall return-rate evidence. Call get_return_rates(dimension='overall') "
                         "for the original population; code supplies current/comparison/eight-week rates. Do not use revenue tools.")
    query, columns = headline_query(trace, prediction.get("metric"))
    if query is None:
        message = ("Missing overall headline evidence: query current_value/current_revenue, "
                   "comparison_value/comparison_revenue and baseline_8p_mean before explaining the result.")
        if prediction.get("metric") == "revenue":
            message += (" Call run_sql now with the FULL get_schema.revenue_attribution_query_template. "
                        "Copy it verbatim and replace ONLY {country} for the original question using the glossary. "
                        "Keep every CTE and SELECT column, including current_value, comparison_value and baseline_8p_mean. "
                        "Do not return another answer until that query succeeds; partial channel rows, rolling averages "
                        "and an unaliased AVG(revenue) do not supply the required overall fields.")
        raise ValueError(message)
    values = {target: query["rows"][0][source] for target, source in columns.items()}
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in values.values()):
        raise ValueError("Overall headline evidence must be finite numbers.")
    if any(not math.isclose(row[source], values[target], rel_tol=1e-6, abs_tol=1e-6)
           for row in query["rows"] for target, source in columns.items()):
        raise ValueError("Headline totals must refer to one overall population, not individual channel rows.")
    if ("current_revenue" in query["rows"][0] or query.get("revenue_alias_used")) and prediction.get("metric") != "revenue":
        raise ValueError("These overall totals are revenue; supporting sessions do not change the target metric.")
    return {**prediction, **values}


SESSION_SHARE = re.compile(r"\b(?:shares?|weights?|proportions?)\s+(?:of|in)\s+(?:(?:the|all|total|overall)\s+)*(?:sessions|(?:session[ -])?traffic)\b|\b(?:session|traffic)[ -](?:traffic[ -])?(?:shares?|weights?|proportions?)\b", re.I)
PURCHASE_SHARE = re.compile(r"\b(?:shares?|weights?|proportions?)\s+(?:of|in)\s+(?:(?:the|all|total|overall)\s+)*(?:conversions|purchases|orders|(?:purchase|converted)[ -]sessions)\b|\b(?:conversion|purchase|converted)(?:[ -]session)?[ -](?:shares?|weights?|proportions?)\b", re.I)


def share_clauses(prediction):
    """Targeted English share phrases, keeping own-rate clauses separate."""
    if prediction.get("metric") != "conversion_rate":
        return []
    texts = [prediction.get("conclusion", ""), prediction.get("uncertainty", ""),
             prediction.get("hypothesis_check", {}).get("evidence", "")]
    return [clause for text in texts for clause in re.split(r"[,.;]|\b(?:while|whereas|but|and)\b", text, flags=re.I)
            if re.search(r"\b(shares?|weights?|proportions?)\b", clause, re.I)]


def explanation_errors(prediction):
    fields = {"conclusion": prediction.get("conclusion", ""), "uncertainty": prediction.get("uncertainty", ""),
              "hypothesis explanation": prediction.get("hypothesis_check", {}).get("evidence", "")}
    texts = fields.values()
    errors = []
    if any(re.search(r"[\d%$€£¥]", text) for text in texts):
        errors.append("Use qualitative explanations only, without numerals, currency symbols or percentages; code fills the report facts and units.")
    if any(re.search(r"\b(calendar|holidays?|festivals?|pre[- ]?sale)\b", text, re.I) for text in texts):
        errors.append("Leave calendar statements to the code-generated country/time check; remove them from model prose.")
    if any(not SESSION_SHARE.search(clause) or PURCHASE_SHARE.search(clause) for clause in share_clauses(prediction)):
        errors.append("Session share wording must match query evidence: explicitly use source sessions / all sessions. "
                      "Do not substitute source purchase sessions / all purchase sessions; these use different denominators. "
                      "Leave converted-session share statements to the code-generated facts.")
    ranks = r"\b(contribut(?:ion|or)\w*|dominat\w*|dominan\w*|largest|biggest|smallest|majority|minority)\b|\b(main|primary|leading)\s+(driver|drag)\b"
    blocked = [name for name, text in fields.items() if re.search(ranks, text, re.I)
               or (re.search(r"\bcontribut(?:e|es|ed|ing)\b", text, re.I)
                   and re.search(r"\b(channels?|shares?|rank\w*)\b", text, re.I))]
    if blocked:
        driver = prediction.get("main_driver") or {}
        if prediction.get("metric") == "conversion_rate" and driver.get("dimension") == "session_source" and driver.get("value"):
            errors.append("Leave channel contribution and ranking statements to code; remove them from model prose. "
                          "Rewrite these fields: " + ", ".join(blocked) + f". Use the concrete name {driver['value']!r} "
                          "as the subject. Delete role labels and rank adjectives before or after that name. "
                          "Keep its queried session-share direction and own conversion behavior; do not change the categorical answer.")
        else:
            errors.append("Leave channel contribution and ranking statements to code; remove them from model prose. "
                          "Rewrite these fields: " + ", ".join(blocked) + ". Delete all cross-channel comparisons, including negations "
                          "such as 'not the primary driver' and 'no channel dominates'. Describe the named member ONLY "
                          "against its OWN baseline; do not compare its size or role with other channels.")
    return errors


def calendar_context(trace, calendar, metric=None):
    """Match documented events to the headline SQL's country and fixed periods."""
    headline, _ = headline_query(trace, metric)
    scopes = []
    if headline:
        sources = set(headline.get("headline_sources", {"all": headline["evidence_id"]}).values())
        for source in sources:
            query = next((q for q in trace if q.get("evidence_id") == source), {})
            if query.get("tool") in ("get_return_rates", "get_conversion_rates", "get_shipping_times", "get_delivery_times", "get_aov", "get_cancel_rates", "get_orders", "get_units", "get_session_counts"):
                scopes.append(query["scope_country"])
                continue
            if query.get("tool") == "get_revenue" and "scope_country" in query:
                scopes.append(query["scope_country"])
                continue
            if query.get("tool") == "get_revenue" and len(query.get("parameters", [])) == 1:
                scopes.append(query["parameters"][0])  # Bound country in the code-owned template.
                continue
            try:
                tree = sqlglot.parse_one(query.get("query", ""), read="duckdb")
                wheres = list(tree.find_all(exp.Where))
                countries = {right.this for where in wheres for eq in where.find_all(exp.EQ)
                             for left, right in ((eq.left, eq.right), (eq.right, eq.left))
                             if isinstance(left, exp.Column) and left.name.lower() == "country"
                             and isinstance(right, exp.Literal) and right.is_string}
                filtered = any(col.name.lower() == "country" for where in wheres for col in where.find_all(exp.Column))
                if len(countries) > 1 or (filtered and not countries):
                    return {"scope_validated": False, "country": None, "matched_events": []}
                scopes.append(next(iter(countries), None))
            except (sqlglot.errors.ParseError, AttributeError):
                return {"scope_validated": False, "country": None, "matched_events": []}
    resolved = bool(scopes) and all(scope == scopes[0] for scope in scopes)
    country = scopes[0] if resolved else None
    matched = []
    if resolved:
        for event in calendar.get("events", []):
            if event.get("scope", {}).get("country") not in (None, country):
                continue
            start, end = (date.fromisoformat(str(event[key])) for key in ("start", "end"))
            periods = [name for name, period in calendar["periods"].items()
                       if start <= date.fromisoformat(str(period["end"]))
                       and date.fromisoformat(str(period["start"])) <= end]
            if periods:
                matched.append({"name": event["name"], "country": event.get("scope", {}).get("country"),
                                "start": str(start), "end": str(end), "overlapping_periods": periods})
    return {"scope_validated": resolved, "country": country, "matched_events": matched}


def return_evidence_errors(prediction, trace):
    """Validate a chosen country as well as a category; neither bypasses rate/mix checks."""
    if prediction.get("metric") != "return_rate" or prediction.get("anomaly_exists") is not True:
        return []
    queries = {q.get("dimension"): q for q in trace if q.get("tool") == "get_return_rates"
               and q.get("ok") and q.get("rows") and q.get("dominant_member")}
    driver = prediction.get("main_driver") or {}
    category = queries.get("category")
    if category is None:
        return ["Missing category return-rate evidence. Call get_return_rates(dimension='category') now; keep the original overall population."]
    errors = []
    dimension = driver.get("dimension")
    if prediction.get("root_cause_type") == "category_return_spike" and dimension != "category":
        errors.append("category_return_spike requires main_driver.dimension='category' and the observed category name.")
    if dimension not in ("category", "country"):
        return errors + ["Return-rate attribution requires a supported category or country member."]
    query = queries.get(dimension)
    if query is None:
        return errors + [f"Missing {dimension} return-rate evidence. Call get_return_rates(dimension='{dimension}')."]
    if driver.get("value") != query["dominant_member"]:
        errors.append(f"Saved {dimension} rate/mix effects select {query['dominant_member']!r}; revise main_driver.value.")
    member = next(row for row in query["rows"] if row[dimension] == query["dominant_member"])
    if dimension == "category":
        if member["rate_effect"] > abs(member["mix_effect"]) and prediction.get("root_cause_type") != "category_return_spike":
            errors.append("The observed category increase is a rate effect, not a mix shift. Use category_return_spike and the observed category member.")
    else:
        rate, mix = (sum(row[key] for row in query["rows"]) for key in ("rate_effect", "mix_effect"))
        if prediction.get("root_cause_type") == "mix_shift" and abs(rate) >= abs(mix):
            errors.append("Country mix_shift contradicts the observed country rate/mix effects: own-rate changes exceed denominator-weight changes.")
        category_member = next(row for row in category["rows"] if row["category"] == category["dominant_member"])
        if (category_member["rate_effect"] > abs(category_member["mix_effect"])
                and category_member["rate_effect"] + category_member["mix_effect"] > member["rate_effect"] + member["mix_effect"]):
            errors.append(f"The category rate increase is more concentrated than the selected country effect. "
                          f"Use category_return_spike with category={category['dominant_member']!r}, using the existing results; a country projection does not replace it.")
    return errors


def orders_evidence_errors(question, prediction, trace, calendar, dictionary):
    """Check the original order population, weekly baseline and calendar comparison."""
    if prediction.get("metric") != "orders":
        return []
    query = next((q for q in reversed(trace) if q.get("tool") == "get_orders" and q.get("ok") and q.get("rows")), None)
    if query is None:
        return ["Missing original-population order-count evidence. Call get_orders() before interpreting sessions or calendar context."]
    errors = []
    if query.get("scope_country") != question_target(question, dictionary)["country"]:
        errors.append("Order-count evidence must keep the original country population; do not replace it with a channel or site-wide count.")
    start = date.fromisoformat(str(calendar["periods"]["baseline"]["start"]))
    expected = {str(start + timedelta(weeks=i)) for i in range(9)}
    rows = {str(row["week_start"])[:10]: row for row in query["rows"]}
    if len(query["rows"]) != 9 or set(rows) != expected:
        return errors + ["Order evidence requires the current week and exactly eight complete prior weekly counts."]
    current = rows[str(calendar["periods"]["current_period"]["start"])]["orders"]
    comparison = rows[str(calendar["periods"]["comparison_period"]["start"])]["orders"]
    baseline = sum(row["orders"] for week, row in rows.items() if week != str(calendar["periods"]["current_period"]["start"])) / 8
    if any(not math.isclose(row[field], value, rel_tol=1e-6, abs_tol=1e-6) for row in rows.values()
           for field, value in (("current_value", current), ("comparison_value", comparison), ("baseline_8p_mean", baseline))):
        errors.append("Order headline values must reconcile with the current/comparison counts and the eight prior weekly mean.")
    if baseline > 0:
        anomaly = abs(current / baseline - 1) > dictionary["anomaly_definition"]["threshold"]
        if prediction.get("anomaly_exists") is not anomaly:
            errors.append(f"Order anomaly_exists must be {str(anomaly).lower()} from its eight-week baseline; week-over-week decline alone is insufficient.")
        if anomaly and current < baseline:
            sessions = {dimension: next((q for q in reversed(trace) if q.get("tool") == "get_sessions"
                        and q.get("ok") and q.get("rows") and dimension in q["rows"][0]), None)
                        for dimension in ("session_source", "browser")}
            for dimension, evidence in sessions.items():
                if evidence is None:
                    errors.append(f"An anomalous order decline requires get_sessions(dimension='{dimension}') to separate traffic volume from conversion.")
            source_evidence = sessions["session_source"]
            if traffic_loss_question(question) and source_evidence:
                members = source_evidence.get("period_summary", [])
                current_sessions = sum(r["current_sessions"] for r in members if r.get("current_sessions") is not None)
                baseline_sessions = sum(r["baseline_sessions"] for r in members if r.get("baseline_sessions") is not None)
                if baseline_sessions > 0:
                    change = current_sessions / baseline_sessions - 1
                    expected_verdict = "supported" if change < -dictionary["anomaly_definition"]["threshold"] else "rejected"
                    if prediction.get("hypothesis_check", {}).get("verdict") != expected_verdict:
                        errors.append(f"The traffic-loss hypothesis concerns total session volume, which changed {change:+.2%} versus its eight-week baseline; set hypothesis_check.verdict={expected_verdict!r}.")
            driver = prediction.get("main_driver") or {}
            if prediction.get("root_cause_type") == "channel_traffic_drop" and sessions["session_source"]:
                source = min((r for r in sessions["session_source"].get("period_summary", [])
                              if r.get("current_sessions") is not None and r.get("baseline_sessions") is not None),
                             key=lambda r: r["current_sessions"] - r["baseline_sessions"], default=None)
                reverse = {value: key for key, value in dictionary["glossary"]["channels"]["mapping"].items()}
                expected_driver = reverse.get(source["session_source"]) if source else None
                if expected_driver and driver != {"dimension": "traffic_source", "value": expected_driver}:
                    errors.append(f"Order acquisition-channel attribution uses traffic_source={expected_driver!r} from the queried session_source={source['session_source']!r}; revise main_driver.dimension and value.")
        if not anomaly:
            events = calendar_context(trace, calendar, "orders")["matched_events"]
            prior_event = any("comparison_period" in e["overlapping_periods"] and "current_period" not in e["overlapping_periods"] for e in events)
            cause = "no_anomaly_calendar_effect" if current < comparison and prior_event else "no_anomaly"
            if prediction.get("root_cause_type") != cause or prediction.get("main_driver") is not None:
                errors.append(f"Orders are within the eight-week threshold; the country/time-matched comparison context requires root_cause_type={cause!r} and main_driver=null. Calendar context explains the comparison, not a baseline anomaly.")
    return errors


def session_count_evidence_errors(question, prediction, trace, calendar, dictionary):
    """Check session-volume headlines and a documented comparison-week effect."""
    if prediction.get("metric") != "sessions":
        return []
    query = next((q for q in reversed(trace) if q.get("tool") == "get_session_counts"
                  and q.get("ok") and q.get("rows")), None)
    if query is None:
        return ["Missing total-session evidence. Call get_session_counts() in the original country population."]
    errors = []
    if query.get("scope_country") != question_target(question, dictionary)["country"]:
        errors.append("Session-count evidence must use the original country population.")
    start = date.fromisoformat(str(calendar["periods"]["baseline"]["start"]))
    expected = {str(start + timedelta(weeks=i)) for i in range(9)}
    rows = {str(row["week_start"])[:10]: row for row in query["rows"]}
    if len(query["rows"]) != 9 or set(rows) != expected:
        return errors + ["Session evidence requires current and eight complete prior weekly counts."]
    current = rows[str(calendar["periods"]["current_period"]["start"])]["sessions"]
    comparison = rows[str(calendar["periods"]["comparison_period"]["start"])]["sessions"]
    baseline = sum(row["sessions"] for week, row in rows.items()
                   if week != str(calendar["periods"]["current_period"]["start"])) / 8
    if baseline > 0:
        anomalous = abs(current / baseline - 1) > dictionary["anomaly_definition"]["threshold"]
        if prediction.get("anomaly_exists") is not anomalous:
            errors.append(f"Session anomaly_exists must be {str(anomalous).lower()} from the eight-week baseline.")
        if not anomalous:
            events = calendar_context(trace, calendar, "sessions")["matched_events"]
            prior_event = any("comparison_period" in event["overlapping_periods"]
                              and "current_period" not in event["overlapping_periods"] for event in events)
            cause = "no_anomaly_calendar_effect" if current < comparison and prior_event else "no_anomaly"
            if prediction.get("root_cause_type") != cause or prediction.get("main_driver") is not None:
                errors.append(f"Session volume is within the baseline threshold; use root_cause_type={cause!r} and main_driver=null for the documented comparison context.")
    return errors


def cancel_evidence_errors(question, prediction, trace, dictionary):
    """Check orders-grain cancellation counts, scope and observed country evidence."""
    if prediction.get("metric") != "cancel_rate":
        return []
    views = {q.get("dimension"): q for q in trace if q.get("tool") == "get_cancel_rates" and q.get("ok") and q.get("rows")}
    missing = [f"get_cancel_rates(dimension='{dimension}')" for dimension in ("overall", "country") if dimension not in views]
    if missing:
        return ["Missing cancellation-rate evidence. Call " + "; ".join(missing) + " in the original population."]
    errors = []
    target = question_target(question, dictionary)
    if any(q.get("scope_country") != target["country"] for q in views.values()):
        errors.append("Cancellation-rate evidence must keep the original overall scope, including all countries for a site-wide question.")
    if any(q.get("scope_traffic_source") != target["traffic_source"] for q in views.values()):
        errors.append("Cancellation-rate evidence must keep the original acquisition-channel scope in every view.")
    if any(row.get("baseline_observed_weeks") != 8 for q in views.values() for row in q["rows"]):
        errors.append("Cancellation-rate evidence requires eight observed prior weekly values, excluding the current week.")
    overall, countries = views["overall"]["rows"][0], views["country"]
    for period in ("current", "comparison", "baseline"):
        for field in ("numerator", "denominator"):
            key = f"{period}_{field}"
            if not math.isclose(sum(row[key] for row in countries["rows"]), overall[key], rel_tol=1e-6, abs_tol=1e-6):
                errors.append("Country cancelled-order and all-order counts must reconcile with the original overall population.")
    if prediction.get("anomaly_exists") is True:
        driver = prediction.get("main_driver") or {}
        if driver.get("dimension") != "country" or driver.get("value") != countries.get("dominant_member"):
            errors.append(f"Cancellation rate/mix effects select country={countries.get('dominant_member')!r}; use the observed country name.")
        member = next((row for row in countries["rows"] if row["country"] == driver.get("value")), None)
        if member and member["baseline_8p_mean"] and member["current_value"] is not None:
            increase = member["current_value"] / member["baseline_8p_mean"] - 1 > dictionary["anomaly_definition"]["threshold"]
            if increase and member["rate_effect"] > abs(member["mix_effect"]) and prediction.get("root_cause_type") != "country_cancel_spike":
                errors.append("The observed country's own cancellation-rate increase dominates its mix effect; use country_cancel_spike with the observed country.")
            if not increase and prediction.get("root_cause_type") == "country_cancel_spike":
                errors.append("The selected country does not show an own cancellation-rate increase beyond the threshold; revise the mechanism/member using existing results.")
    return list(dict.fromkeys(errors))


def shipping_evidence_errors(question, prediction, trace, dictionary):
    """Validate item-grain shipping evidence and observed center attribution, without gold."""
    metric = prediction.get("metric")
    if metric not in ("avg_ship_days", "avg_delivery_days"):
        return []
    tool = "get_delivery_times" if metric == "avg_delivery_days" else "get_shipping_times"
    views = {q.get("dimension"): q for q in trace if q.get("tool") == tool and q.get("ok") and q.get("rows")}
    missing = [f"{tool}(dimension='{dimension}')" for dimension in ("overall", "distribution_center") if dimension not in views]
    if missing:
        measure = "delivery" if metric == "avg_delivery_days" else "shipping"
        return [f"Missing {measure}-time evidence. Call " + "; ".join(missing) + " in the original population."]
    errors = []
    target = question_target(question, dictionary)
    if any(q.get("scope_country") != target["country"] for q in views.values()):
        errors.append("Shipping-time evidence must keep the original overall country scope, including all countries for a site-wide question.")
    if any(row.get("baseline_observed_weeks") != 8 for q in views.values() for row in q["rows"]):
        errors.append("Shipping-time evidence requires eight observed prior weekly values, excluding the current week.")
    overall, centers = views["overall"]["rows"][0], views["distribution_center"]
    for period in ("current", "comparison", "baseline"):
        for field in ("numerator", "denominator"):
            key = f"{period}_{field}"
            if not math.isclose(sum(row[key] for row in centers["rows"]), overall[key], rel_tol=1e-6, abs_tol=1e-6):
                errors.append("Distribution-center shipped-item counts and total shipping days must reconcile with the overall population.")
    if prediction.get("anomaly_exists") is True:
        driver = prediction.get("main_driver") or {}
        if driver.get("dimension") != "distribution_center" or driver.get("value") != centers.get("dominant_member"):
            errors.append(f"Shipping-time rate/mix effects select distribution_center={centers.get('dominant_member')!r}; use the observed name, not Unknown or a revenue channel.")
        member = next((row for row in centers["rows"] if row["distribution_center"] == driver.get("value")), None)
        if member and member["baseline_8p_mean"] and member["current_value"] is not None:
            increase = member["current_value"] / member["baseline_8p_mean"] - 1 > dictionary["anomaly_definition"]["threshold"]
            if increase and member["rate_effect"] > abs(member["mix_effect"]) and prediction.get("root_cause_type") != "fulfillment_delay_dc":
                measure = "delivery" if metric == "avg_delivery_days" else "shipping"
                errors.append(f"The observed center's own {measure}-time increase dominates its mix effect; set root_cause_type='fulfillment_delay_dc' and keep the observed center.")
            if not increase and prediction.get("root_cause_type") == "fulfillment_delay_dc":
                errors.append("The selected center does not show an own shipping-time increase beyond the threshold; revise the mechanism/member using existing results.")
    return list(dict.fromkeys(errors))


def conversion_evidence_errors(prediction, trace):
    """Keep overall conversion, member rates and denominator mix distinct."""
    if prediction.get("metric") != "conversion_rate":
        return []
    errors = []
    views = {q.get("dimension"): q for q in trace if q.get("tool") == "get_conversion_rates"
             and q.get("ok") and q.get("rows")}
    if not {"overall", "session_source"} <= views.keys():
        return ["Missing conversion evidence. Call get_conversion_rates for overall and session_source views before explaining the mechanism or testing the channel hypothesis."]
    overall, channels = views["overall"]["rows"][0], views["session_source"]
    for clause in share_clauses(prediction):
        phrase = SESSION_SHARE.search(clause)
        if not phrase or PURCHASE_SHARE.search(clause):
            continue  # Denominator wording is checked by explanation_errors.
        named = [row for row in channels["rows"] if re.search(r"(?<!\w)" + re.escape(row["session_source"]) + r"(?!\w)", clause, re.I)]
        member = named[0] if len(named) == 1 else next((row for row in channels["rows"]
                    if row["session_source"] == (prediction.get("main_driver") or {}).get("value")), None)
        if member is None or len(named) > 1:
            errors.append("Session share description needs one observed session source; clarify the source using existing results.")
            continue
        reference = "comparison_weight" if re.search(r"last week|previous week|prior week|week.over.week|comparison", clause, re.I) else "baseline_weight"
        change = member["current_weight"] - member[reference]
        # Only the share predicate (and a directly preceding adjective) describes its direction.
        predicate = clause[max(0, phrase.start() - 12):]
        up = bool(re.search(r"\b(increas\w*|grew|grow\w*|rose|risen|higher|larger)\b", predicate, re.I))
        down = bool(re.search(r"\b(decreas\w*|declin\w*|fell|fallen|lower|smaller|shrank)\b", predicate, re.I))
        negated = bool(re.search(r"\b(no|not|never)\b", predicate, re.I))
        stable = bool(re.search(r"\b(stable|unchanged)\b", predicate, re.I))
        wrong = ((up and not down and (change > 1e-6 if negated else change <= 1e-6))
                 or (down and not up and (change < -1e-6 if negated else change >= -1e-6))
                 or (stable and not math.isclose(member["current_weight"], member[reference], rel_tol=.05, abs_tol=1e-6)))
        if wrong:
            errors.append(f"Session share direction for {member['session_source']!r} contradicts its queried {reference}; revise the text using existing results.")
    for period in ("current", "comparison", "baseline"):
        for field in ("numerator", "denominator"):
            key = f"{period}_{field}"
            if not math.isclose(sum(row[key] for row in channels["rows"]), overall[key], rel_tol=1e-6, abs_tol=1e-6):
                errors.append("Conversion channel session/purchase-session counts must reconcile with the overall population.")
        if not math.isclose(sum(row[f"{period}_weight"] for row in channels["rows"]), 1, abs_tol=1e-6):
            errors.append("Conversion traffic weights must sum to one for each period.")
    if prediction.get("anomaly_exists") is True:
        browser = views.get("browser")
        if channels.get("mechanism") == "funnel_conversion_drop" and browser is None:
            errors.append("Missing browser conversion evidence. Call get_conversion_rates(dimension='browser') to locate the concentrated own-rate change.")
            return list(dict.fromkeys(errors))
        driver = prediction.get("main_driver") or {}
        dimension, member = "session_source", channels.get("dominant_member")
        if channels.get("mechanism") == "funnel_conversion_drop" and browser:
            direction = -1 if overall["current_value"] < overall["baseline_8p_mean"] else 1
            source_effect = max((direction * row["rate_effect"] for row in channels["rows"] if row["rate_effect"] is not None), default=0)
            browser_member = max((row for row in browser["rows"] if row["rate_effect"] is not None),
                                 key=lambda row: direction * row["rate_effect"], default=None)
            if browser_member and direction * browser_member["rate_effect"] > 1.25 * max(source_effect, 0):
                dimension, member = "browser", browser_member["browser"]
        if driver.get("dimension") != dimension or driver.get("value") != member:
            errors.append(f"Conversion evidence selects {dimension}={member!r} from the concentrated observed rate/mix effects; revise both main_driver fields.")
        if prediction.get("root_cause_type") != channels.get("mechanism"):
            errors.append(f"Observed channel rate versus traffic-weight effects support root_cause_type={channels.get('mechanism')!r}. Stable member rates can coexist with an anomalous overall rate when traffic weights change.")
    hypothesis = prediction.get("hypothesis_check", {})
    if (re.search(r"\bchannel\b", hypothesis.get("hypothesis", ""), re.I)
            and re.search(r"\bconversion\b", hypothesis.get("hypothesis", ""), re.I)
            and re.search(r"\b(worse|deteriorat\w*|drop\w*|declin\w*|decreas\w*)\b", hypothesis.get("hypothesis", ""), re.I)):
        expected = "supported" if channels.get("own_rate_declines") else "rejected"
        if hypothesis.get("verdict") != expected:
            errors.append(f"The channel-own-conversion hypothesis must be {expected!r} based on each channel's own eight-week rate, independently of the overall anomaly and traffic weights.")
    return list(dict.fromkeys(errors))


def report_view(prediction, trace):
    """Presentation-only copy: queried source facts, with model decisions untouched."""
    driver = prediction.get("main_driver") or {}
    if prediction.get("metric") == "sessions" and prediction.get("anomaly_exists") is False:
        query = next((q for q in reversed(trace) if q.get("tool") == "get_session_counts"
                      and q.get("ok") and q.get("rows")), None)
        if query:
            prediction = {**prediction, "conclusion": "Session volume in the original question population remained within its normal eight-week baseline range."}
    if prediction.get("metric") == "revenue":
        dictionary = yaml.safe_load((Path(__file__).resolve().parent / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))

        def facts(name, changes):
            threshold = dictionary["anomaly_definition"]["threshold"]
            return " ".join(f"{name}'s {label} " +
                            ("remained near" if abs(change) <= threshold else "was above" if change > 0 else "was below") +
                            " its eight-week baseline." for label, change in changes.items())

        hypothesis = prediction.get("hypothesis_check", {})
        evidence = hypothesis.get("evidence", "")
        expected = named_channel_hypothesis(hypothesis.get("hypothesis", ""), trace, dictionary)
        if expected and expected.get("changes"):
            evidence = facts(expected["channel"], {"revenue": expected["changes"]["revenue"],
                             "session volume": expected["changes"]["sessions"],
                             "own conversion rate": expected["changes"]["conversion"]})
        elif hypothesis.get("verdict") == "not_applicable":
            evidence = ""
        if evidence != hypothesis.get("evidence", ""):
            prediction = {**prediction, "hypothesis_check": {**hypothesis, "evidence": evidence}}
        if prediction.get("anomaly_exists") is False:
            headline = next((q for q in reversed(trace) if q.get("tool") == "get_revenue"
                             and q.get("ok") and q.get("headline_check", {}).get("anomaly_exists") is False), None)
            if headline:
                prediction = {**prediction, "conclusion": "Revenue in the original question population remained within its normal eight-week baseline range."}
    if prediction.get("metric") == "revenue" and driver.get("dimension") == "category":
        member = next((row for q in reversed(trace) if q.get("tool") == "get_category_revenue" and q.get("ok")
                       for row in q.get("rows", []) if row.get("category") == driver.get("value")), None)
        measures = {"revenue": "revenue", "units": "non-cancelled unit count", "avg_unit_price": "average unit price"}
        if member and all(type(member.get(f"{period}_{measure}")) in (int, float)
                          and math.isfinite(member[f"{period}_{measure}"])
                          and (period != "baseline" or member[f"{period}_{measure}"] > 0)
                          for measure in measures for period in ("current", "baseline")):
            changes = {label: member[f"current_{measure}"] / member[f"baseline_{measure}"] - 1
                       for measure, label in measures.items()}
            return {**prediction, "conclusion": facts(member["category"], changes)}
    if prediction.get("metric") == "revenue" and driver.get("dimension") == "traffic_source":
        member = next((row for q in reversed(trace) if q.get("tool") == "get_revenue" and q.get("ok")
                       for row in q.get("rows", []) if row.get("traffic_source") == driver.get("value")), None)
        if member and member["baseline_revenue"] > 0:
            source = dictionary["glossary"]["channels"]["mapping"].get(driver["value"])
            sessions = next((row for q in reversed(trace) if q.get("tool") == "get_sessions" and q.get("ok")
                             for row in q.get("period_summary", []) if row.get("session_source") == source), None)

            changes = {"revenue": member["current_revenue"] / member["baseline_revenue"] - 1}
            if sessions:
                changes.update({"session volume": sessions["sessions_change_vs_baseline"],
                                "own conversion rate": sessions["conversion_rate_change_vs_baseline"]})
            return {**prediction, "conclusion": facts(driver["value"], changes)}
    if prediction.get("metric") == "orders":
        query = next((q for q in reversed(trace) if q.get("tool") == "get_orders" and q.get("ok") and q.get("rows") and q.get("headline_check")), None)
        if query:
            row = query["rows"][0]
            scope = query.get("scope_country") or "The site's"
            subject = f"{scope}'s" if query.get("scope_country") else scope
            movement = "outside" if query["headline_check"]["anomaly_exists"] else "within"
            comparison = "below" if row["current_value"] < row["comparison_value"] else "above" if row["current_value"] > row["comparison_value"] else "equal to"
            return {**prediction, "conclusion": f"{subject} non-cancelled order count was {movement} the normal range relative to its eight-week baseline. Its count was {comparison} the comparison week."}
    if prediction.get("metric") == "cancel_rate" and driver.get("dimension") == "country":
        member = next((row for q in reversed(trace) if q.get("tool") == "get_cancel_rates" and q.get("ok")
                       for row in q.get("rows", []) if row.get("country") == driver.get("value")), None)
        if member and member["current_value"] is not None and member["baseline_8p_mean"] is not None:
            movement = "above" if member["current_value"] > member["baseline_8p_mean"] else "below" if member["current_value"] < member["baseline_8p_mean"] else "at"
            return {**prediction, "conclusion": f"{driver['value']}'s own order cancellation rate was {movement} its eight-week baseline."}
    if prediction.get("metric") in ("avg_ship_days", "avg_delivery_days") and driver.get("dimension") == "distribution_center":
        tool = "get_delivery_times" if prediction["metric"] == "avg_delivery_days" else "get_shipping_times"
        member = next((row for q in reversed(trace) if q.get("tool") == tool and q.get("ok")
                       for row in q.get("rows", []) if row.get("distribution_center") == driver.get("value")), None)
        if member and member["current_value"] is not None and member["baseline_8p_mean"] is not None:
            movement = "above" if member["current_value"] > member["baseline_8p_mean"] else "below" if member["current_value"] < member["baseline_8p_mean"] else "at"
            measure = "delivery" if prediction["metric"] == "avg_delivery_days" else "shipping"
            return {**prediction, "conclusion": f"{driver['value']}'s own average {measure} time was {movement} its eight-week baseline."}
    if prediction.get("metric") == "return_rate":
        query = next((q for q in reversed(trace) if q.get("tool") == "get_return_rates"
                      and q.get("dimension") == driver.get("dimension") and q.get("ok")), None)
        member = next((row for row in query.get("rows", []) if row.get(driver.get("dimension")) == driver.get("value")), None) if query else None
        if member:
            movement = "above" if member["current_value"] > member["baseline_8p_mean"] else "below" if member["current_value"] < member["baseline_8p_mean"] else "at"
            return {**prediction, "conclusion": f"{driver['value']}'s own return rate was {movement} its eight-week baseline."}
    if prediction.get("metric") == "revenue" and driver.get("dimension") == "browser":
        member = next((row for q in reversed(trace) if q.get("tool") == "get_sessions" and q.get("ok")
                       for row in q.get("period_summary", []) if row.get("browser") == driver.get("value")), None)
        if member:
            source = driver["value"]
            movements = {key: "remained near" if abs(member[key]) <= .05 else "was above" if member[key] > 0 else "was below"
                         for key in ("sessions_change_vs_baseline", "conversion_rate_change_vs_baseline")}
            return {**prediction, "conclusion": f"{source}'s session volume {movements['sessions_change_vs_baseline']} its eight-week baseline. "
                    f"{source}'s own conversion rate {movements['conversion_rate_change_vs_baseline']} its eight-week baseline."}
    if prediction.get("metric") != "conversion_rate":
        return prediction
    query = next((q for q in reversed(trace) if q.get("tool") == "get_conversion_rates"
                  and q.get("dimension") == "session_source" and q.get("ok") and q.get("rows")), None)
    member = next((row for row in query["rows"] if row["session_source"] == driver.get("value")), None) if query else None
    if driver.get("dimension") != "session_source" or member is None:
        return prediction  # Missing/wrong driver is still rejected by the existing checks.
    source = member["session_source"]
    rate = ("remained near" if math.isclose(member["current_value"], member["baseline_8p_mean"], rel_tol=.05, abs_tol=1e-6)
            else "was above" if member["current_value"] > member["baseline_8p_mean"] else "was below")
    weight = ("kept an unchanged share of sessions" if math.isclose(member["current_weight"], member["baseline_weight"], abs_tol=1e-6)
              else "increased its share of sessions" if member["current_weight"] > member["baseline_weight"] else "decreased its share of sessions")
    conclusion = f"{source}'s own conversion rate {rate} its eight-week baseline. {source} {weight} compared with its eight-week baseline."
    hypothesis = prediction.get("hypothesis_check", {})
    declines = query.get("own_rate_declines", [])
    evidence = ("Own conversion-rate declines beyond the anomaly threshold were observed for " + ", ".join(declines) + "."
                if declines else "No queried session source showed an own-conversion-rate decline beyond the anomaly threshold.")
    if hypothesis.get("verdict") == "not_applicable":
        evidence = ""
    return {**prediction, "conclusion": conclusion,
            "hypothesis_check": {**hypothesis, "evidence": evidence}}


def check_report(question, status, prediction, trace, calendar, dictionary, report_text=None, runtime_errors=(), method="single_agent"):
    """Targeted report acceptance, independent of gold and model calls."""
    if not isinstance(prediction, dict):
        return {"passed": False, "errors": ["No valid prediction for report acceptance."], "statements": [],
                "calendar": None, "contribution": None, "scope": "Targeted report consistency checks."}
    view = report_view(prediction, trace)
    errors = explanation_errors(view)
    errors += return_evidence_errors(prediction, trace)
    errors += conversion_evidence_errors(view, trace)
    errors += revenue_evidence_errors(question, prediction, trace, dictionary)
    errors += shipping_evidence_errors(question, prediction, trace, dictionary)
    errors += cancel_evidence_errors(question, prediction, trace, dictionary)
    errors += orders_evidence_errors(question, prediction, trace, calendar, dictionary)
    errors += session_count_evidence_errors(question, prediction, trace, calendar, dictionary)
    context = calendar_context(trace, calendar, prediction.get("metric"))
    target = question_target(question, dictionary)
    if target["metric"] and target["metric"] != prediction.get("metric"):
        errors.append(f"Original question metric is {target['metric']!r}; the report must not switch to {prediction.get('metric')!r}.")
    if target["metric"] and context["scope_validated"] and context["country"] != target["country"]:
        errors.append(f"Original question overall scope is {target['country'] or 'all countries'}; "
                      f"the headline query uses {context['country'] or 'all countries'}.")
    if target["metric"] == "return_rate" and any(q.get("tool") == "get_return_rates" and q.get("ok")
            and q.get("scope_country") != target["country"] for q in trace):
        errors.append("Return-rate breakdown scope differs from the original question population.")
    if target["metric"] == "return_rate" and any(q.get("tool") == "get_return_rates" and q.get("ok")
            and q.get("scope_department") != target["department"] for q in trace):
        errors.append("Return-rate breakdown department differs from the original question population.")
    if target["metric"] == "conversion_rate" and any(q.get("tool") == "get_conversion_rates" and q.get("ok")
            and q.get("scope_country") != target["country"] for q in trace):
        errors.append("Conversion-rate breakdown scope differs from the original question population.")
    if target["metric"] == "cancel_rate" and any(q.get("tool") == "get_cancel_rates" and q.get("ok")
            and q.get("scope_traffic_source") != target["traffic_source"] for q in trace):
        errors.append("Cancellation-rate scope differs from the original acquisition channel.")
    statements = []
    if target["metric"] == "cancel_rate":
        statements.append("Cancellation rate uses Cancelled orders / all orders, bucketed by order creation week. Baselines average eight complete prior weekly rates; country cancelled/all-order counts are checked against the original overall population.")
        if target["traffic_source"]:
            statements.append(f"Original question population is acquisition channel {target['traffic_source']}; both cancellation views use this same filter.")
    if target["metric"] == "avg_ship_days":
        statements.append("Shipping time uses shipped order items: seconds from item creation to item shipment / 86400, in days. Baselines average the eight complete prior weekly values; center counts and total shipping days are checked against the original overall population.")
    if target["metric"] == "avg_delivery_days":
        statements.append("Delivery time uses delivered order items: seconds from item creation to item delivery / 86400, in days. Baselines average the eight complete prior weekly values; center counts and total delivery days are checked against the original population.")
    if target["department"]:
        statements.append(f"Original question population: product department {target['department']}; {target['country'] or 'all countries'}.")
        if any(q.get("tool") == "get_category_revenue" and q.get("ok") and q.get("rows") for q in trace):
            statements.append("Category revenue and non-cancelled units are checked against the original department totals. "
                              "Category average unit prices use revenue / units; their baseline is the mean of prior weekly prices. "
                              "Revenue decomposition supports the mechanism and does not replace category localization.")
    if not context["scope_validated"]:
        errors.append("Calendar scope requires consistent country filters in the overall SQL results.")
    scope = context["country"] or "all countries"
    if context["matched_events"]:
        for event in context["matched_events"]:
            statements.append(f"Documented event matching {scope}: {event['name']} "
                              f"({event['start']} to {event['end']}; {', '.join(event['overlapping_periods'])}). "
                              "A scope/time match alone does not establish causation.")
    else:
        statements.append(f"No documented calendar event matches the overall {scope} scope and analysis periods; no calendar attribution is made.")
    if prediction.get("root_cause_type") == "no_anomaly_calendar_effect" and not context["matched_events"]:
        errors.append("The calendar root-cause label has no event matching this country and time range.")
    facts = report_facts(prediction, trace, calendar, dictionary)
    conversion = next((q for q in reversed(trace) if q.get("tool") == "get_conversion_rates" and q.get("ok")
                       and q.get("dimension") == "session_source" and q.get("dominant_member")), None)
    if prediction.get("metric") == "conversion_rate" and conversion and (prediction.get("main_driver") or {}).get("dimension") == "session_source":
        member = next(row for row in conversion["rows"] if row["session_source"] == conversion["dominant_member"])
        delta = facts[0]["current"] - facts[0]["baseline"]
        residual = delta - conversion["rate_effect"] - conversion["mix_effect"]
        purchase_total = sum(row["current_numerator"] for row in conversion["rows"])
        purchase_share = f"{member['current_numerator'] / purchase_total:.2%}" if purchase_total else "N/A"
        statements.append(f"Channel decomposition versus the eight-week reference: own-rate effect {conversion['rate_effect'] * 100:+.4f} pp; "
                          f"traffic-mix effect {conversion['mix_effect'] * 100:+.4f} pp ({conversion['evidence_id']}). "
                          f"{member['session_source']} has the largest same-direction combined effect: "
                          f"{(member['rate_effect'] + member['mix_effect']) * 100:+.4f} pp; "
                          f"its session traffic weight (source sessions / all sessions) is {member['current_weight']:.2%} versus {member['baseline_weight']:.2%} at baseline. "
                          f"Its converted-session share (source purchase sessions / all purchase sessions) is {purchase_share}; "
                          "this numerator share is distinct from the session denominator weight used for mix effects. "
                          f"Its own conversion is {member['current_value']:.2%} versus {member['baseline_8p_mean']:.2%}. "
                          f"The difference from the headline change is {residual * 100:+.4f} pp because the headline averages weekly overall rates "
                          "while decomposition uses average denominator weights and member weekly rates. "
                          "These effects describe the observed data and do not establish an operational trigger.")
    if prediction.get("metric") == "conversion_rate" and (prediction.get("main_driver") or {}).get("dimension") == "browser":
        browser = next((q for q in reversed(trace) if q.get("tool") == "get_conversion_rates"
                        and q.get("dimension") == "browser" and q.get("ok") and q.get("rows")), None)
        member = next((row for row in browser["rows"] if row["browser"] == prediction["main_driver"]["value"]), None) if browser else None
        if member:
            statements.append(f"Browser {member['browser']} has own conversion {member['current_value']:.2%} versus "
                              f"{member['baseline_8p_mean']:.2%} at baseline; its rate effect is "
                              f"{member['rate_effect'] * 100:+.4f} pp ({browser['evidence_id']}). "
                              "This observed concentration does not establish an operational trigger.")
    channels = [fact for fact in facts if fact["metric"] == "revenue" and fact["scope"].startswith("Channel ")]
    contribution = None
    if not channels and prediction.get("metric") == "revenue":
        errors.append("Missing full channel contribution evidence. Call run_sql now with the FULL "
                      "get_schema.revenue_attribution_query_template; copy it verbatim and replace ONLY {country} "
                      "for the original question. Keep all channels and current_revenue, comparison_revenue, "
                      "baseline_revenue plus the overall headline columns. Code needs these columns to generate "
                      "the contribution paragraph; unbounded baseline sums or differently named partial rows are insufficient.")
    if channels and prediction.get("metric") == "revenue":
        overall = facts[0]
        totals = ("current", "baseline", "comparison") if all(row["comparison"] is not None for row in channels) else ("current", "baseline")
        if any(not math.isclose(sum(row[key] for row in channels), overall[key], rel_tol=1e-6, abs_tol=1e-6)
               for key in totals):
            errors.append("Channel contribution evidence does not reconcile with the overall current/comparison/baseline totals.")
        delta = overall["current"] - overall["baseline"]
        if abs(delta) > 1e-9:
            leader = (max if delta > 0 else min)(channels, key=lambda row: row["current"] - row["baseline"])
            share = (leader["current"] - leader["baseline"]) / delta
            contribution = {"member": leader["scope"].removeprefix("Channel "), "share": share,
                            "delta": leader["current"] - leader["baseline"], "basis": "eight-week mean",
                            "evidence_id": leader["evidence_id"]}
            statements.append(f"{contribution['member']} has the largest same-direction revenue contribution "
                              f"versus the eight-week mean: {share:.2%} of the overall change ({leader['evidence_id']}).")
        else:
            statements.append("Overall revenue equals its eight-week mean; net-change contribution shares are undefined.")
        if prediction.get("anomaly_exists") is False:
            statements.append("These channel changes describe ordinary variation; no anomaly driver is assigned.")
    decomposition = next((q for q in reversed(trace) if q.get("tool") == "get_revenue_decomposition"
                          and q.get("ok") and q.get("period_summary")), None)
    if decomposition:
        summary = decomposition["period_summary"]["revenue"]
        if (any(not math.isclose(row["revenue"], row["orders"] * row["units_per_order"] * row["avg_unit_price"],
                                 rel_tol=1e-6, abs_tol=1e-6) for row in decomposition["rows"])
                or any(not math.isclose(summary[key], facts[0][key], rel_tol=1e-6, abs_tol=1e-6)
                       for key in ("current", "comparison", "baseline"))):
            errors.append("Revenue decomposition must reconcile with headline revenue and the per-week orders x units_per_order x avg_unit_price identity.")
        statements.append("Revenue = orders × units per order × average unit price is verified per week "
                          f"({decomposition['evidence_id']}). Baseline facts average weekly values; "
                          "factor-change references use ratios of eight-week totals to preserve the multiplicative identity.")
    if report_text is not None:
        expected = render_report(question, status, prediction, facts, runtime_errors, statements, trace=trace, method=method)
        if report_text != expected:
            errors.append("Published report differs from the checked prose, calendar statements, contribution statements or numeric facts.")
    return {"passed": not errors, "errors": errors, "calendar": context, "contribution": contribution,
            "statements": statements, "question_target": target,
            "scope": "Country/time-matched calendar statements, code-generated channel contributions, controlled prose and report rendering; not unrestricted semantic judging."}


def report_facts(prediction, trace, calendar, dictionary):
    """Return typed numeric facts taken from evidence, without parsing model prose."""
    queries = [q for q in trace if q.get("ok") and q.get("rows")]
    metric = prediction["metric"]
    headline, columns = headline_query(queries, metric)
    facts = [{"scope": "Overall question population", "metric": metric,
              "unit": "%" if dictionary["metrics"][metric]["unit"] == "rate" else dictionary["metrics"][metric]["unit"],
              "current": headline["rows"][0][columns["current_period_value"]],
              "comparison": headline["rows"][0][columns["comparison_period_value"]],
              "baseline": headline["rows"][0]["baseline_8p_mean"], "evidence_id": headline["evidence_id"],
              "source_evidence": headline.get("headline_sources", {key: headline["evidence_id"] for key in HEADLINE})}]
    if headline.get("scope_department"):
        facts[0]["scope"] = f"Department {headline['scope_department']} ({headline.get('scope_country') or 'all countries'})"
    channels = next((q for q in reversed(queries) if q.get("tool") == "get_revenue"), None) or next((q for q in reversed(queries) if all(
        {"traffic_source", "current_revenue"} <= row.keys()
        and ("baseline_revenue" in row or "baseline_8p_mean" in row) for row in q["rows"])), None)
    if channels and metric == "revenue":
        channel_rows = [{**row, "baseline_revenue": row.get("baseline_revenue", row.get("baseline_8p_mean"))}
                        for row in channels["rows"]]
        total_delta = sum(row["current_revenue"] - row["baseline_revenue"] for row in channel_rows)
        for row in channel_rows:
            scope = "Channel " + row["traffic_source"]
            facts.append({"scope": scope, "metric": "revenue", "unit": "money",
                          "current": row["current_revenue"], "comparison": row.get("comparison_revenue"),
                          "baseline": row["baseline_revenue"], "evidence_id": channels["evidence_id"]})
            facts.append({"scope": scope, "metric": "contribution_to_baseline_change", "unit": "%",
                          "current": (row["current_revenue"] - row["baseline_revenue"]) / total_delta if total_delta else None,
                          "comparison": None, "baseline": None, "evidence_id": channels["evidence_id"]})
    if metric == "revenue":
        categories = next((q for q in reversed(queries) if q.get("tool") == "get_category_revenue"), None)
        for row in categories["rows"] if categories else []:
            for measure, unit in (("revenue", "money"), ("units", "count"), ("avg_unit_price", "money")):
                facts.append({"scope": f"Category {row['category']}", "metric": measure, "unit": unit,
                              **{period: row[f"{period}_{measure}"] for period in ("current", "comparison", "baseline")},
                              "evidence_id": categories["evidence_id"]})
    if metric == "cancel_rate":
        for dimension in ("overall", "country"):
            query = next((q for q in reversed(queries) if q.get("tool") == "get_cancel_rates" and q.get("dimension") == dimension), None)
            for row in query["rows"] if query else []:
                scope = "Overall question population" if dimension == "overall" else f"Country {row['country']}"
                if dimension != "overall":
                    facts.append({"scope": scope, "metric": "cancel_rate", "unit": "%", "current": row["current_value"],
                                  "comparison": row["comparison_value"], "baseline": row["baseline_8p_mean"], "evidence_id": query["evidence_id"]})
                for measure, field in (("cancelled_orders", "numerator"), ("all_orders", "denominator")):
                    facts.append({"scope": scope, "metric": measure, "unit": "count",
                                  **{period: row[f"{period}_{field}"] for period in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
    if metric in ("avg_ship_days", "avg_delivery_days"):
        tool = "get_delivery_times" if metric == "avg_delivery_days" else "get_shipping_times"
        for dimension in ("overall", "distribution_center"):
            query = next((q for q in reversed(queries) if q.get("tool") == tool and q.get("dimension") == dimension), None)
            for row in query["rows"] if query else []:
                scope = "Overall question population" if dimension == "overall" else f"Distribution center {row['distribution_center']}"
                if dimension != "overall":
                    facts.append({"scope": scope, "metric": metric, "unit": "days", "current": row["current_value"],
                                  "comparison": row["comparison_value"], "baseline": row["baseline_8p_mean"], "evidence_id": query["evidence_id"]})
                facts.append({"scope": scope, "metric": "delivered_items" if metric == "avg_delivery_days" else "shipped_items", "unit": "count",
                              **{period: row[f"{period}_denominator"] for period in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
    if metric == "return_rate":
        for dimension, label in (("overall", "Overall question population"), ("category", "Category"), ("country", "Country")):
            query = next((q for q in reversed(queries) if q.get("tool") == "get_return_rates"
                          and q.get("dimension") == dimension), None)
            for row in query["rows"] if query else []:
                scope = label if dimension == "overall" else f"{label} {row[dimension]}"
                if dimension != "overall":
                    facts.append({"scope": scope, "metric": "return_rate", "unit": "%", "current": row["current_value"],
                                  "comparison": row["comparison_value"], "baseline": row["baseline_8p_mean"], "evidence_id": query["evidence_id"]})
                for measure, field in (("returned_items", "numerator"), ("non_cancelled_items", "denominator")):
                    facts.append({"scope": scope, "metric": measure, "unit": "count", "current": row[f"current_{field}"],
                                  "comparison": row[f"comparison_{field}"], "baseline": row[f"baseline_{field}"], "evidence_id": query["evidence_id"]})
    if metric == "conversion_rate":
        for dimension in ("overall", "session_source", "browser"):
            query = next((q for q in reversed(queries) if q.get("tool") == "get_conversion_rates"
                          and q.get("dimension") == dimension), None)
            for row in query["rows"] if query else []:
                scope = ("Overall question population" if dimension == "overall" else
                         f"Session source {row['session_source']}" if dimension == "session_source" else
                         f"Browser {row['browser']}")
                measures = [("sessions", "denominator", "sessions"), ("purchase_sessions", "numerator", "sessions")]
                for measure, field, unit in measures:
                    facts.append({"scope": scope, "metric": measure, "unit": unit,
                                  **{key: row[f"{key}_{field}"] for key in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
                if dimension != "overall":
                    facts.append({"scope": scope, "metric": "conversion_rate", "unit": "%", "current": row["current_value"],
                                  "comparison": row["comparison_value"], "baseline": row["baseline_8p_mean"], "evidence_id": query["evidence_id"]})
                    facts.append({"scope": scope, "metric": "traffic_weight", "unit": "%",
                                  **{key: row[f"{key}_weight"] for key in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
                    facts.append({"scope": scope, "metric": "purchase_session_share", "unit": "%",
                                  **{key: row[f"{key}_numerator"] / total if (total := sum(r[f"{key}_numerator"] for r in query["rows"])) else None
                                     for key in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
                    for effect in ("rate_effect", "mix_effect"):
                        facts.append({"scope": scope, "metric": effect, "unit": "pp", "current": row[effect],
                                      "comparison": None, "baseline": None, "evidence_id": query["evidence_id"]})
    decomposition = next((q for q in reversed(queries) if q.get("tool") == "get_revenue_decomposition"
                          and q.get("period_summary")), None)
    if decomposition:
        periods = calendar["periods"]
        rows = {str(row["week_start"])[:10]: row for row in decomposition["rows"]}
        current_week = str(periods["current_period"]["start"])
        baseline = [row for week, row in rows.items() if str(periods["baseline"]["start"]) <= week < current_week]
        for measure in ("orders", "units", "units_per_order", "avg_unit_price", "aov"):
            facts.append({"scope": "Revenue decomposition", "metric": measure,
                          "unit": dictionary["metrics"][measure]["unit"],
                          "current": rows[current_week][measure],
                          "comparison": rows[str(periods["comparison_period"]["start"])][measure],
                          "baseline": sum(row[measure] for row in baseline) / len(periods["baseline"]["weeks"]),
                          "evidence_id": decomposition["evidence_id"]})
    for dimension in ("session_source", "browser"):
        sessions = next((q for q in reversed(queries) if q.get("tool") == "get_sessions"
                         and dimension in q["rows"][0]), None)
        if sessions is None:
            continue
        current_week = str(calendar["periods"]["current_period"]["start"])
        previous_week = str(calendar["periods"]["comparison_period"]["start"])
        baseline_start = str(calendar["periods"]["baseline"]["start"])
        count = len(calendar["periods"]["baseline"]["weeks"])
        mapping = {value: key for key, value in dictionary["glossary"]["channels"]["mapping"].items()}
        for source in sorted({row[dimension] for row in sessions["rows"]}):
            rows = {str(row["week_start"])[:10]: row for row in sessions["rows"] if row[dimension] == source}
            baseline = [row for week, row in rows.items() if baseline_start <= week < current_week]
            for measure in ("sessions", "purchase_sessions", "conversion_rate"):
                scope = f"Browser {source}" if dimension == "browser" else f"Channel {mapping.get(source, source)} ({source})"
                facts.append({"scope": scope, "metric": measure,
                              "unit": "%" if measure == "conversion_rate" else "sessions",
                              "current": rows.get(current_week, {}).get(measure),
                              "comparison": rows.get(previous_week, {}).get(measure),
                              "baseline": sum(row[measure] for row in baseline) / count if len(baseline) == count else None,
                              "evidence_id": sessions["evidence_id"]})
    return facts


def render_summary_chart(facts):
    """Draw the checked overall KPI values without asking a model to invent numbers."""
    from html import escape
    fact = next((row for row in facts if row.get("scope") == "Overall question population"
                 and all(isinstance(row.get(key), (int, float)) for key in ("current", "comparison", "baseline"))), None)
    if fact is None:
        return None
    values = [("Eight-week mean", fact["baseline"], "#6b7280"),
              ("Previous week", fact["comparison"], "#2563eb"),
              ("Current week", fact["current"], "#c45a00")]
    top = max(value for _, value, _ in values) or 1
    unit = fact["unit"]
    scale = 100 if unit in ("%", "pp") else 1
    suffix = "%" if unit in ("%", "pp") else ""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="250" viewBox="0 0 720 250" role="img" aria-label="Overall KPI comparison">',
             '<rect width="720" height="250" fill="white"/>',
             f'<text x="25" y="32" font-family="Arial" font-size="18" fill="#1f2937">{escape(fact["metric"])}: checked overall values</text>']
    for index, (label, value, color) in enumerate(values):
        y = 59 + index * 59
        width = max(0, round(405 * value / top))
        shown = f"{value * scale:,.2f}{suffix}"
        parts += [f'<text x="25" y="{y + 20}" font-family="Arial" font-size="14" fill="#374151">{label}</text>',
                  f'<rect x="155" y="{y}" width="{width}" height="27" fill="{color}"/>',
                  f'<text x="{min(570, 165 + width)}" y="{y + 20}" font-family="Arial" font-size="14" fill="#111827">{shown}</text>']
    parts += [f'<text x="25" y="240" font-family="Arial" font-size="11" fill="#6b7280">Evidence: {escape(str(fact["evidence_id"]))} · unit: {escape(unit)}</text>',
              '</svg>']
    return "\n".join(parts) + "\n"


def render_report(question, status, prediction, facts, errors, statements=(), trace=(), method="single_agent"):
    def number(value, unit):
        if value is None:
            return "N/A"
        if unit in ("%", "pp"):
            return f"{value * 100:,.2f}"
        return f"{value:,.2f}" if unit == "money" else f"{value:,.2f}".rstrip("0").rstrip(".")
    view = report_view(prediction, trace)
    prose = view if not explanation_errors(view) else {}
    title = ("Fixed SQL playbook investigation" if prediction.get("method") == "sql_playbook"
             else "Two-agent investigation" if method == "multi_agent" else "Single-agent investigation")
    lines = [f"# {title}", "", f"Status: {status}", "", question, "",
             "## Explanation", "", prose.get("conclusion", "Explanation requires revision."), "",
             prose.get("hypothesis_check", {}).get("evidence", ""), "",
             prose.get("uncertainty", ""), ""]
    if statements:
        lines += ["## Checked context and contribution", "", "\n\n".join(statements), ""]
    if method == "multi_agent" and render_summary_chart(facts) is not None:
        lines += ["## KPI comparison", "", "![Checked overall KPI comparison](chart.svg)", ""]
    lines += ["## Verified numeric facts", "",
             ("Revenue uses the dictionary's money unit; a currency is not specified in that dictionary."
              if any(fact["unit"] == "money" for fact in facts) else "Rates with unit % are displayed as percentages."), "",
             "| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |",
             "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for fact in facts:
        values = [number(fact[key], fact["unit"]) for key in ("current", "comparison", "baseline")]
        lines.append("| " + " | ".join([fact["scope"], fact["metric"], fact["unit"], *values, fact["evidence_id"]]) + " |")
    if errors:
        lines += ["", "Checks / limitations:", *[f"- {error}" for error in errors]]
    return "\n".join(lines) + "\n"
