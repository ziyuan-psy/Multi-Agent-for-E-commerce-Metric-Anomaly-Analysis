"""Boundary checks and evidence reuse for one live investigation."""
from __future__ import annotations

import re

import yaml

from investigation_support import clarification_issue
from multi_reporting import question_target
from multi_security import mutation_request_reason


def dictionary(root):
    return yaml.safe_load((root / "config/metric_dictionary.yaml").read_text(encoding="utf-8"))


def classify(question: str, root, metric: str | None = None) -> tuple[str, str, dict | None]:
    """Return action, user-facing message, and fixed-scope target."""
    if reason := mutation_request_reason(question):
        return "rejected", reason, None
    text = question.strip()
    if not text or len(text) > 1000:
        return "clarify", "Enter one question of at most 1,000 characters.", None
    if re.search(r"\b(?:19|20)\d{2}\b", text) and not re.search(r"\b2026\b", text):
        return "unsupported", "This demo investigates Nov 2–8, 2026. Start a new investigation for another supported snapshot.", None
    if re.search(r"\b(?:yesterday|today|tomorrow|next week|last month|last year|2026-(?!11-0[2-8]))\b", text, re.I):
        return "unsupported", "This demo investigates Nov 2–8, 2026.", None
    data = dictionary(root)
    target = question_target(text, data)
    found = target.get("metric")
    if re.search(r"\b(?:joke|weather|president|recipe|movie|sports)\b", text, re.I):
        return "unsupported", "I can investigate the selected e-commerce snapshot and supported KPIs.", None
    metric_words = [
        ("revenue", r"\b(?:revenue|sales)\b"), ("orders", r"\borders?\b"),
        ("return_rate", r"\breturns?(?:\s+rate)?\b"), ("cancel_rate", r"\b(?:cancel(?:lation)?\s+rate|cancelled\s+orders?)\b"),
        ("conversion_rate", r"\bconversion\s+rate\b"), ("avg_delivery_days", r"\bdelivery\s+(?:time|days?)\b"),
        ("avg_ship_days", r"\bshipping\s+(?:time|days?)\b"), ("sessions", r"\b(?:sessions?|traffic)\b"),
    ]
    mentioned = {name for name, pattern in metric_words if re.search(pattern, text, re.I)}
    if metric is None and len(mentioned) > 1 and not re.search(r"\b(?:caused by|because|due to|while|rather than|instead of)\b", text, re.I):
        return "clarify", "Which one KPI should I investigate first?", None
    if metric and len(mentioned) > 1 and not re.search(r"\b(?:caused by|because|due to|while|rather than|instead of)\b", text, re.I):
        return "clarify", "Ask about one KPI at a time in this investigation.", None
    if metric and found and found != metric:
        # Basket size and price are factors of a revenue investigation.
        if not (metric == "revenue" and re.search(r"\b(?:basket\s+size|units?\s+per\s+order|prices?|unit\s+price|aov)\b", text, re.I)):
            return "new_thread", "That asks about another KPI. Start a new investigation so its evidence stays separate.", None
    if metric is None:
        issue = clarification_issue(text, target, "2026-11-08", data)
        if issue:
            return "clarify", issue, None
        if not re.search(r"\b(?:why|what|how|which|did|was|were|is|are|show|compare|investigate|explain)\b", text, re.I):
            return "unsupported", "Ask about an e-commerce KPI in the selected case for Nov 2–8, 2026.", None
    elif re.search(r"\b(?:it|that|this|they)\b", text, re.I) and not re.search(r"\b(?:revenue|orders?|basket|units?|price|country|channel|category|rate|delivery|shipping|sessions?)\b", text, re.I):
        return "clarify", "What does ‘it’ refer to? Name the KPI or factor you want to check.", None
    return "ok", "", target


def answer_from_facts(question: str, run: dict) -> str | None:
    """Only answer a simple numeric follow-up from a completed, checked report."""
    if run.get("status") != "completed":
        return None
    text = question.lower()
    metric = None
    if re.search(r"\b(?:basket\s+size|units?\s+per\s+order)\b", text):
        metric = "units_per_order"
    elif re.search(r"\b(?:average\s+unit\s+price|unit\s+price)\b", text):
        metric = "avg_unit_price"
    elif re.search(r"\b(?:revenue|sales)\b", text) and re.search(r"\b(?:how much|change|current|baseline)\b", text):
        metric = "revenue"
    if not metric or re.search(r"\b(?:why|cause|driver|country|category|channel|segment)\b", text):
        if re.search(r"\b(?:why|cause|driver|category|channel|segment)\b", text):
            return None
        metric = None
    facts = run.get("facts") or []
    country = next((row for row in facts if row.get("scope", "").startswith("Country ") and
                    re.search(r"(?<!\w)" + re.escape(row["scope"][8:]) + r"(?!\w)", question, re.I)), None)
    if country and not re.search(r"\b(?:why|cause|driver|contribut|largest|biggest|most)\b", text):
        delta = (country["current"] / country["baseline"] - 1) * 100 if country["baseline"] else 0
        return (f"{country['scope'][8:]} revenue was ${country['current']:,.2f} versus its eight-week mean "
                f"of ${country['baseline']:,.2f}, a {abs(delta):.1f}% "
                f"{'decrease' if delta < 0 else 'increase'} [{country['evidence_id']}].")
    if not metric:
        return None
    row = next((x for x in facts if x.get("metric") == metric and
                x.get("scope") in ("Revenue decomposition", "Overall question population") and
                isinstance(x.get("current"), (int, float)) and isinstance(x.get("baseline"), (int, float))), None)
    if row is None or not row["baseline"]:
        return None
    current, baseline = row["current"], row["baseline"]
    delta = (current / baseline - 1) * 100
    label = {"units_per_order": "Units per order (basket size)", "avg_unit_price": "Average unit price",
             "revenue": "Revenue"}[metric]
    unit = "$" if row.get("unit") == "money" else ""
    return (f"{label} was {unit}{current:,.2f} in the current week versus an eight-week mean of "
            f"{unit}{baseline:,.2f}, a {abs(delta):.1f}% {'decrease' if delta < 0 else 'increase'} "
            f"[{row['evidence_id']}].")
