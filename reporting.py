"""Bind report numbers and units to query evidence; the model supplies prose."""
import math
import re
from datetime import date

import sqlglot
from sqlglot import exp


HEADLINE = {"current_period_value": "current_value",
            "comparison_period_value": "comparison_value", "baseline_8p_mean": "baseline_8p_mean"}


def question_target(question, dictionary):
    """Resolve explicit metric words and country names; no country means all."""
    aliases = {key: key for key in dictionary["metrics"]}
    aliases.update({key.replace("_", " "): key for key in dictionary["metrics"]})
    for words, metric in dictionary.get("glossary", {}).get("metrics", {}).items():
        if metric in dictionary["metrics"]:
            aliases.update({word.strip(): metric for word in words.split(" / ")})
    matches = [(match.start(), -len(word), metric) for word, metric in aliases.items()
               if (match := re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", question, re.I))]
    metric = min(matches)[2] if matches else None
    countries = {}
    for words, country in dictionary.get("glossary", {}).get("countries", {}).get("aliases", {}).items():
        countries[country] = country
        countries.update({word.strip(): country for word in words.split(" / ")})
    country_matches = [(match.start(), country) for word, country in countries.items()
                       if (match := re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", question,
                                              0 if word == "US" else re.I))]
    return {"metric": metric, "country": min(country_matches)[1] if country_matches else None}


def headline_query(trace, metric=None):
    trace = [q for q in trace if (metric in (None, "revenue") or q.get("tool") != "get_revenue")
             and (metric is None or q.get("metric", metric) == metric)]
    validated = [q for q in trace if q.get("ok") and q.get("rows") and (
        (q.get("tool") == "get_revenue" and metric in (None, "revenue")) or
        (q.get("tool") == "get_return_rates" and q.get("dimension") == "overall" and metric in (None, "return_rate")) or
        (q.get("tool") == "get_conversion_rates" and q.get("dimension") == "overall" and metric in (None, "conversion_rate")))]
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


def explanation_errors(prediction):
    fields = {"conclusion": prediction.get("conclusion", ""), "uncertainty": prediction.get("uncertainty", ""),
              "hypothesis explanation": prediction.get("hypothesis_check", {}).get("evidence", "")}
    texts = fields.values()
    errors = []
    if any(re.search(r"[\d%$€£¥]", text) for text in texts):
        errors.append("Use qualitative explanations only, without numerals, currency symbols or percentages; code fills the report facts and units.")
    if any(re.search(r"\b(calendar|holidays?|festivals?|pre[- ]?sale)\b", text, re.I) for text in texts):
        errors.append("Leave calendar statements to the code-generated country/time check; remove them from model prose.")
    ranks = r"\b(contribut(?:ion|or)\w*|dominat\w*|dominan\w*|largest|biggest|smallest|majority|minority)\b|\b(main|primary|leading)\s+(driver|drag)\b"
    blocked = [name for name, text in fields.items() if re.search(ranks, text, re.I)
               or (re.search(r"\bcontribut(?:e|es|ed|ing)\b", text, re.I)
                   and re.search(r"\b(channels?|shares?|rank\w*)\b", text, re.I))]
    if blocked:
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
            if query.get("tool") in ("get_return_rates", "get_conversion_rates"):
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
    for period in ("current", "comparison", "baseline"):
        for field in ("numerator", "denominator"):
            key = f"{period}_{field}"
            if not math.isclose(sum(row[key] for row in channels["rows"]), overall[key], rel_tol=1e-6, abs_tol=1e-6):
                errors.append("Conversion channel session/purchase-session counts must reconcile with the overall population.")
        if not math.isclose(sum(row[f"{period}_weight"] for row in channels["rows"]), 1, abs_tol=1e-6):
            errors.append("Conversion traffic weights must sum to one for each period.")
    if prediction.get("anomaly_exists") is True:
        driver = prediction.get("main_driver") or {}
        if driver.get("dimension") != "session_source" or driver.get("value") != channels.get("dominant_member"):
            errors.append(f"Conversion rate/mix evidence selects session_source={channels.get('dominant_member')!r}; use the observed session source, not a revenue channel or country.")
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


def check_report(question, status, prediction, trace, calendar, dictionary, report_text=None, runtime_errors=()):
    """Targeted report acceptance, independent of gold and model calls."""
    if not isinstance(prediction, dict):
        return {"passed": False, "errors": ["No valid prediction for report acceptance."], "statements": [],
                "calendar": None, "contribution": None, "scope": "Targeted report consistency checks."}
    errors = explanation_errors(prediction)
    errors += conversion_evidence_errors(prediction, trace)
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
    if target["metric"] == "conversion_rate" and any(q.get("tool") == "get_conversion_rates" and q.get("ok")
            and q.get("scope_country") != target["country"] for q in trace):
        errors.append("Conversion-rate breakdown scope differs from the original question population.")
    statements = []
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
    if prediction.get("metric") == "conversion_rate" and conversion:
        member = next(row for row in conversion["rows"] if row["session_source"] == conversion["dominant_member"])
        delta = facts[0]["current"] - facts[0]["baseline"]
        residual = delta - conversion["rate_effect"] - conversion["mix_effect"]
        statements.append(f"Channel decomposition versus the eight-week reference: own-rate effect {conversion['rate_effect'] * 100:+.4f} pp; "
                          f"traffic-mix effect {conversion['mix_effect'] * 100:+.4f} pp ({conversion['evidence_id']}). "
                          f"{member['session_source']} has the largest same-direction combined effect: "
                          f"{(member['rate_effect'] + member['mix_effect']) * 100:+.4f} pp; "
                          f"its traffic weight is {member['current_weight']:.2%} versus {member['baseline_weight']:.2%} at baseline, "
                          f"and its own conversion is {member['current_value']:.2%} versus {member['baseline_8p_mean']:.2%}. "
                          f"The difference from the headline change is {residual * 100:+.4f} pp because the headline averages weekly overall rates "
                          "while decomposition uses average denominator weights and member weekly rates. "
                          "These effects describe the observed data and do not establish an operational trigger.")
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
        expected = render_report(question, status, prediction, facts, runtime_errors, statements)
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
        for dimension in ("overall", "session_source"):
            query = next((q for q in reversed(queries) if q.get("tool") == "get_conversion_rates"
                          and q.get("dimension") == dimension), None)
            for row in query["rows"] if query else []:
                scope = "Overall question population" if dimension == "overall" else f"Session source {row['session_source']}"
                measures = [("sessions", "denominator", "sessions"), ("purchase_sessions", "numerator", "sessions")]
                for measure, field, unit in measures:
                    facts.append({"scope": scope, "metric": measure, "unit": unit,
                                  **{key: row[f"{key}_{field}"] for key in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
                if dimension != "overall":
                    facts.append({"scope": scope, "metric": "conversion_rate", "unit": "%", "current": row["current_value"],
                                  "comparison": row["comparison_value"], "baseline": row["baseline_8p_mean"], "evidence_id": query["evidence_id"]})
                    facts.append({"scope": scope, "metric": "traffic_weight", "unit": "%",
                                  **{key: row[f"{key}_weight"] for key in ("current", "comparison", "baseline")}, "evidence_id": query["evidence_id"]})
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


def render_report(question, status, prediction, facts, errors, statements=()):
    def number(value, unit):
        if value is None:
            return "N/A"
        if unit in ("%", "pp"):
            return f"{value * 100:,.2f}"
        return f"{value:,.2f}" if unit == "money" else f"{value:,.2f}".rstrip("0").rstrip(".")
    prose = prediction if not explanation_errors(prediction) else {}
    lines = ["# Single-agent investigation", "", f"Status: {status}", "", question, "",
             "## Explanation", "", prose.get("conclusion", "Explanation requires revision."), "",
             prose.get("hypothesis_check", {}).get("evidence", ""), "",
             prose.get("uncertainty", ""), ""]
    if statements:
        lines += ["## Checked context and contribution", "", "\n\n".join(statements), ""]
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
