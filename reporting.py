"""Bind report numbers and units to query evidence; the model supplies prose."""
import math
import re


HEADLINE = {"current_period_value": "current_value",
            "comparison_period_value": "comparison_value", "baseline_8p_mean": "baseline_8p_mean"}


def bind_headline_values(prediction, trace):
    query = next((q for q in reversed(trace) if q.get("ok") and q.get("rows")
                  and all(set(HEADLINE.values()) <= row.keys() for row in q["rows"])), None)
    if query is None:
        raise ValueError("Query overall current_value, comparison_value and baseline_8p_mean before explaining the result.")
    values = {target: query["rows"][0][source] for target, source in HEADLINE.items()}
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in values.values()):
        raise ValueError("Overall headline evidence must be finite numbers.")
    if any(not math.isclose(row[source], values[target], rel_tol=1e-6, abs_tol=1e-6)
           for row in query["rows"] for target, source in HEADLINE.items()):
        raise ValueError("Headline totals must refer to one overall population, not individual channel rows.")
    if "current_revenue" in query["rows"][0] and prediction.get("metric") != "revenue":
        raise ValueError("These overall totals are revenue; supporting sessions do not change the target metric.")
    return {**prediction, **values}


def explanation_errors(prediction):
    texts = [prediction.get("conclusion", ""), prediction.get("uncertainty", ""),
             prediction.get("hypothesis_check", {}).get("evidence", "")]
    if any(re.search(r"[\d%$€£¥]", text) for text in texts):
        return ["Use qualitative explanations only, without numerals, currency symbols or percentages; code fills the report facts and units."]
    return []


def report_facts(prediction, trace, calendar, dictionary):
    """Return typed numeric facts taken from evidence, without parsing model prose."""
    queries = [q for q in trace if q.get("ok") and q.get("rows")]
    headline = next(q for q in reversed(queries) if all(set(HEADLINE.values()) <= row.keys() for row in q["rows"]))
    metric = prediction["metric"]
    facts = [{"scope": "Overall question population", "metric": metric,
              "unit": dictionary["metrics"][metric]["unit"],
              "current": headline["rows"][0]["current_value"],
              "comparison": headline["rows"][0]["comparison_value"],
              "baseline": headline["rows"][0]["baseline_8p_mean"], "evidence_id": headline["evidence_id"]}]
    channels = next((q for q in reversed(queries) if all(
        {"traffic_source", "current_revenue"} <= row.keys()
        and ("baseline_revenue" in row or "baseline_8p_mean" in row) for row in q["rows"])), None)
    if channels:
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
    sessions = next((q for q in reversed(queries) if q["tool"] == "get_sessions"), None)
    if sessions:
        current_week = str(calendar["periods"]["current_period"]["start"])
        previous_week = str(calendar["periods"]["comparison_period"]["start"])
        baseline_start = str(calendar["periods"]["baseline"]["start"])
        count = len(calendar["periods"]["baseline"]["weeks"])
        mapping = {value: key for key, value in dictionary["glossary"]["channels"]["mapping"].items()}
        for source in sorted({row["session_source"] for row in sessions["rows"]}):
            rows = {str(row["week_start"])[:10]: row for row in sessions["rows"] if row["session_source"] == source}
            baseline = [row for week, row in rows.items() if baseline_start <= week < current_week]
            for measure in ("sessions", "purchase_sessions", "conversion_rate"):
                facts.append({"scope": f"Channel {mapping.get(source, source)} ({source})", "metric": measure,
                              "unit": "%" if measure == "conversion_rate" else "sessions",
                              "current": rows.get(current_week, {}).get(measure),
                              "comparison": rows.get(previous_week, {}).get(measure),
                              "baseline": sum(row[measure] for row in baseline) / count if len(baseline) == count else None,
                              "evidence_id": sessions["evidence_id"]})
    return facts


def render_report(question, status, prediction, facts, errors):
    def number(value, unit):
        if value is None:
            return "N/A"
        if unit == "%":
            return f"{value * 100:,.2f}"
        return f"{value:,.2f}" if unit == "money" else f"{value:,.2f}".rstrip("0").rstrip(".")
    prose = prediction if not explanation_errors(prediction) else {}
    lines = ["# Single-agent investigation", "", f"Status: {status}", "", question, "",
             "## Explanation", "", prose.get("conclusion", "Explanation requires revision."), "",
             prose.get("hypothesis_check", {}).get("evidence", ""), "",
             prose.get("uncertainty", ""), "", "## Verified numeric facts", "",
             "Revenue uses the dictionary's money unit; a currency is not specified in that dictionary.", "",
             "| Scope | Measure | Unit | Current | Comparison | Eight-week mean | Evidence |",
             "| --- | --- | --- | ---: | ---: | ---: | --- |"]
    for fact in facts:
        values = [number(fact[key], fact["unit"]) for key in ("current", "comparison", "baseline")]
        lines.append("| " + " | ".join([fact["scope"], fact["metric"], fact["unit"], *values, fact["evidence_id"]]) + " |")
    if errors:
        lines += ["", "Checks / limitations:", *[f"- {error}" for error in errors]]
    return "\n".join(lines) + "\n"
