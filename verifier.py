"""Independent, gold-blind review of an investigator draft and its SQL trace."""
from __future__ import annotations

import json
import re


def revenue_identity_question(question):
    """A price or stable-order question requires the revenue identity evidence."""
    return bool(re.search(
        r"\b(pric\w*|orders?\s+(?:held up|stable|flat|unchanged)|"
        r"units?(?:\s+sold)?\s+(?:look\w*|seem\w*|are|were|remain\w*|stay\w*)\s+"
        r"(?:roughly\s+|about\s+)?(?:normal|stable|flat|unchanged))\b", question, re.I))


def selected_revenue_component(decomposition, headline=None):
    """Use the tool's checked component even before the headline query arrives."""
    factors = decomposition.get("factor_changes") or {}
    if decomposition.get("dominant_component") in factors:
        return decomposition["dominant_component"]
    period = (decomposition.get("period_summary") or {}).get("revenue") or {}
    current, baseline = period.get("current"), period.get("baseline")
    if current is not None and baseline is not None:
        declining = current < baseline
    elif headline and headline.get("change_vs_eight_week_mean") is not None:
        declining = headline["change_vs_eight_week_mean"] < 0
    else:
        return None
    return (min if declining else max)(factors, key=factors.get) if factors else None


REVIEW_INSTRUCTION = """You are the independent Verifier for an e-commerce metric investigation.
Review ONLY the original question, the Investigator's draft, and the recorded SQL tool results.
You have no database tools, gold answer, injection rule, or access to past cases.
Return pass only when the stated anomaly, main cause, and user-hypothesis verdict are
supported by the observed results. Check original metric/scope, the eight-week baseline,
contradictory evidence, and whether the claimed mechanism was actually tested.
For a basket-size mechanism, root_cause_type must be aov_drop_basket_size;
units_per_order is the observed factor/main_driver.value, not a cause type.
For revenue decline with stable orders, or a question about price cuts, require
get_revenue_decomposition before approving a cause: compare orders, units_per_order,
and avg_unit_price. A channel revenue shortfall alone does not prove traffic loss;
the matching session series must support the claimed direction and magnitude.
When the draft says there is no anomaly, has no main driver, and makes no basket or
price mechanism claim, do not require revenue decomposition merely to explain a
small week-over-week change. Review the named-channel hypothesis separately.
If evidence is missing, return revise with a short, actionable issue and the exact
missing tool name. Do not guess a new cause or use case-specific knowledge.
On pass, issues and required_queries must both be empty arrays. List a query in
required_queries only if it is absent from the recorded successful tool results.
If the record cannot support a conclusion within the budget, return revise and
say that the Investigator should report uncertainty. No numerical claims without SQL.
"""

REVIEW_FORMAT = {"type": "json_schema", "json_schema": {"name": "verification", "strict": True,
    "schema": {"type": "object", "additionalProperties": False,
        "properties": {
            "decision": {"type": "string", "enum": ["pass", "revise"]},
            "issues": {"type": "array", "items": {"type": "string"}},
            "required_queries": {"type": "array", "items": {"type": "string", "enum": [
                "get_revenue", "get_revenue_decomposition", "get_category_revenue", "get_sessions",
                "get_return_rates", "get_conversion_rates", "get_shipping_times", "get_cancel_rates", "get_orders",
                "get_units", "get_aov", "get_delivery_times", "get_session_counts"]}},
        }, "required": ["decision", "issues", "required_queries"]}}}


def evidence_view(trace):
    """Keep only aggregate observations and query identity; never include case labels."""
    view = []
    for query in trace:
        if query.get("tool") == "get_schema":
            continue
        item = {key: query[key] for key in (
            "tool", "evidence_id", "query", "ok", "error", "scope_country", "scope_department",
            "dimension", "headline_check", "factor_changes", "period_summary", "rows") if key in query}
        if "rows" in item:
            item["rows"] = item["rows"][:60]
        view.append(item)
    return view


def review_message(question, draft, trace):
    return json.dumps({"question": question, "draft": draft,
                       "sql_tool_results": evidence_view(trace)}, ensure_ascii=False, default=str)


def validate_review(review):
    if not isinstance(review, dict) or review.get("decision") not in ("pass", "revise"):
        raise ValueError("Verifier did not return a valid decision.")
    if not isinstance(review.get("issues"), list) or not isinstance(review.get("required_queries"), list):
        raise ValueError("Verifier did not return issues and required_queries lists.")
    if review["decision"] == "revise" and not review["issues"]:
        raise ValueError("Verifier requested revision without an actionable issue.")
    if review["decision"] == "pass" and (review["issues"] or review["required_queries"]):
        review = {**review, "decision": "revise",
                  "issues": review["issues"] or ["Verifier listed a missing query despite marking this draft as passed."]}
    return review


def discard_completed_queries(review, trace, available_tools=None):
    """Keep only queries both missing and executable in this investigation."""
    completed = {q.get("tool") for q in trace if q.get("ok") and q.get("rows")}
    return {**review, "required_queries": [name for name in review["required_queries"]
                                            if name not in completed and
                                            (available_tools is None or name in available_tools)]}


def require_revenue_identity(review, question, draft, trace):
    """Do not accept an untested price/basket explanation, even if the LLM overlooks it."""
    if draft.get("metric") != "revenue":
        return review
    prose = " ".join(str(value) for value in (draft.get("conclusion", ""),
                         (draft.get("hypothesis_check") or {}).get("evidence", "")))
    component_claim = bool(re.search(r"\b(pric\w*|basket|units_per_order|unit[ -]price|decompos\w*)\b", prose, re.I))
    if (draft.get("anomaly_exists") is False and draft.get("main_driver") is None
            and not revenue_identity_question(question) and not component_claim):
        issues = [issue for issue in review["issues"] if not (
            re.search(r"get_revenue_decomposition|revenue decomposition", issue, re.I)
            and not re.search(r"\b(scope|metric|hypothesis|country|calendar|contradict\w*)\b", issue, re.I))]
        queries = [name for name in review["required_queries"] if name != "get_revenue_decomposition"]
        review = {**review, "issues": issues, "required_queries": queries,
                  "decision": "revise" if issues or queries else "pass"}
    needs_identity = (revenue_identity_question(question) or component_claim
                      or draft.get("root_cause_type") in ("aov_drop_basket_size", "price_drop"))
    if needs_identity and not any(q.get("tool") == "get_revenue_decomposition" and q.get("ok")
                                  and q.get("rows") for q in trace):
        issue = ("The question or draft concerns price or basket size, but no revenue decomposition "
                 "was queried. Check orders, units per order, and average unit price before assigning a cause.")
        review = {"decision": "revise", "issues": list(dict.fromkeys([*review["issues"], issue])),
                  "required_queries": list(dict.fromkeys([*review["required_queries"], "get_revenue_decomposition"]))}
    decomposition = next((q for q in reversed(trace) if q.get("tool") == "get_revenue_decomposition"
                          and q.get("ok") and q.get("factor_changes")), None)
    driver = draft.get("main_driver") or {}
    if (decomposition and draft.get("root_cause_type") == "aov_drop_basket_size"
            and driver.get("dimension") != "revenue_decomposition"):
        issue = ("A basket-size explanation supported by get_revenue_decomposition requires "
                 "main_driver.dimension='revenue_decomposition', with the observed factor in "
                 "main_driver.value.")
        review = {"decision": "revise", "issues": list(dict.fromkeys([*review["issues"], issue])),
                  "required_queries": review["required_queries"]}
    if decomposition and driver.get("dimension") == "revenue_decomposition":
        headline = next((q.get("headline_check") for q in reversed(trace) if q.get("headline_check")), None)
        observed = selected_revenue_component(decomposition, headline)
        if observed and driver.get("value") != observed:
            issue = (f"The saved revenue decomposition selects {observed!r} as the largest "
                     "same-direction component. Correct main_driver.value using that SQL result.")
            review = {"decision": "revise", "issues": list(dict.fromkeys([*review["issues"], issue])),
                      "required_queries": review["required_queries"]}
        expected_cause = {"units_per_order": "aov_drop_basket_size",
                          "avg_unit_price": "price_drop"}.get(observed)
        if expected_cause and draft.get("root_cause_type") != expected_cause:
            issue = (f"The observed {observed!r} component requires root_cause_type="
                     f"{expected_cause!r}; keep the factor in main_driver.value.")
            review = {"decision": "revise", "issues": list(dict.fromkeys([*review["issues"], issue])),
                      "required_queries": review["required_queries"]}
    return review
