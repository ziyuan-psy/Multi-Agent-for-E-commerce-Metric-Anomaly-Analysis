"""State, curated memory, clarification, and human handoff for investigations.

Historical model conclusions are an audit trail, never trusted prompt context.
Only explicitly approved, scoped patterns may influence a later investigation.
"""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re

import yaml


class ClarificationNeeded(ValueError):
    """The original question cannot be safely mapped to a metric or time window."""


def clarification_issue(question: str, target: dict, latest_complete_week_end: str,
                        dictionary: dict | None = None) -> str | None:
    # A supporting metric later in the sentence does not resolve an unnamed target.
    if re.search(r"^\s*why\s+(?:did|has|is)\s+it\b", question, re.I):
        return "Which KPI should I investigate (for example, revenue, orders, return rate, conversion rate, shipping time, or cancellation rate)?"
    if not target.get("metric"):
        return "Which KPI should I investigate (for example, revenue, orders, return rate, conversion rate, shipping time, or cancellation rate)?"
    if dictionary:
        countries = set()
        aliases = dictionary.get("glossary", {}).get("countries", {}).get("aliases", {})
        for names, country in aliases.items():
            for name in [*names.split(" / "), country]:
                flags = 0 if name == "US" else re.I
                if re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", question, flags):
                    countries.add(country)
        if len(countries) > 1:
            return "This question names multiple countries. Which single country is the overall population to investigate?"
    words = question.lower()
    unsupported = ("yesterday", "last month", "this month", "last quarter", "today",
                   "last year", "next week", "two weeks ago", "week of", "past month")
    if (any(phrase in words for phrase in unsupported)
            or re.search(r"\b20\d{2}-(?:\d{2}-\d{2}|W\d{2})\b|\b(?:last|past)\s+\d+\s+(?:days?|weeks?|months?)\b", question, re.I)):
        return f"The snapshot covers complete weeks through {latest_complete_week_end}. Which complete week should I compare?"
    return None


def clarify_in_terminal(question: str, dictionary: dict, latest_complete_week_end: str,
                        parse_target, ask=input, max_attempts: int = 2) -> str | None:
    """Collect a clarification before starting ADK; a case/batch run never calls this."""
    for _ in range(max_attempts):
        issue = clarification_issue(question, parse_target(question, dictionary),
                                    latest_complete_week_end, dictionary)
        if issue is None:
            return question
        prompt = ("Enter the KPI, or a full revised question" if issue.startswith("Which KPI")
                  else "Enter a full revised question for the latest complete week")
        try:
            answer = ask(f"{issue}\n{prompt} (or 'cancel'): ").strip()
        except (EOFError, KeyboardInterrupt):
            return None
        if not answer or answer.lower() == "cancel":
            return None
        if issue.startswith("Which KPI") and len(answer.split()) <= 3 and parse_target(answer, dictionary).get("metric"):
            if re.search(r"^\s*why\s+(?:did|has|is)\s+it\b", question, re.I):
                question = re.sub(r"\bit\b", answer, question, count=1, flags=re.I)
            else:
                question = f"{question.rstrip('?')}? The KPI is {answer} for the latest complete week."
        else:
            question = answer
    return question  # The normal non-interactive guard records any remaining ambiguity.


def approved_memory(path: Path, *, snapshot_id: str, metric: str | None,
                    country: str | None, as_of_date: str) -> list[str]:
    """Load only human-approved patterns whose scope and validity match this run."""
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    today = date.fromisoformat(as_of_date)
    patterns = []
    for item in data.get("patterns", []):
        if not isinstance(item, dict) or not item.get("approved") or not item.get("text"):
            continue
        if item.get("snapshot_id") not in (None, snapshot_id):
            continue
        if item.get("metric") not in (None, metric):
            continue
        if item.get("country") not in (None, country):
            continue
        if item.get("valid_from") and today < date.fromisoformat(str(item["valid_from"])):
            continue
        if item.get("valid_until") and today > date.fromisoformat(str(item["valid_until"])):
            continue
        patterns.append(str(item["text"]))
    return patterns[:10]


def memory_context(path: Path, *, split: str, snapshot_id: str, metric: str | None,
                   country: str | None, as_of_date: str) -> list[str]:
    """Held-out runs never retrieve historical investigation memory."""
    if split != "train":
        return []
    return approved_memory(path, snapshot_id=snapshot_id, metric=metric,
                           country=country, as_of_date=as_of_date)


def investigation_state(question: str, target: dict, trace: list[dict],
                        drafts: list[dict], reviews: list[dict], stats: dict,
                        status: str, issues: list[str], events: list[dict] = (),
                        loaded_patterns: list[str] = ()) -> dict:
    hypotheses = []
    for index, draft in enumerate(drafts, 1):
        check = draft.get("hypothesis_check") or {}
        if check.get("hypothesis"):
            hypotheses.append({"draft": index, "hypothesis": check["hypothesis"],
                               "verdict": check.get("verdict"), "evidence": check.get("evidence", "")})
    return {"question": question, "target": target, "status": status,
            "hypotheses": hypotheses,
            "queries": [{key: query.get(key) for key in ("evidence_id", "tool", "ok", "error",
                        "headline_check", "factor_changes", "dominant_member", "cached_from")
                         if key in query} for query in trace],
            "reviews": reviews, "approved_memory_loaded": list(loaded_patterns),
            "feedback": [event["code_feedback"] for event in events
                                           if "code_feedback" in event], "issues": issues,
            "budget": {"tool_calls": stats["tool_calls"], "max_tool_calls": stats["max_tool_calls"],
                       "model_calls": stats["model_calls"], "total_tokens": stats["total_tokens"]}}


def handoff_report(state: dict) -> str:
    lines = ["# Human review handoff", "", f"Status: {state['status']}", "",
             f"Question: {state['question']}", ""]
    if state["status"] == "needs_clarification":
        lines += ["## Ask the user", "", *[f"- {issue}" for issue in state["issues"]], "",
                  "Once clarified, rerun the question. No SQL or model answer was used.", ""]
        return "\n".join(lines)
    target = state["target"]
    budget = state["budget"]
    lines += [f"Target: {target.get('metric') or 'unspecified'}; country: {target.get('country') or 'all countries'}", "",
              f"Tool budget: {budget['tool_calls']}/{budget['max_tool_calls']}", "", "## Checked evidence", ""]
    checked = [q for q in state["queries"] if q.get("ok") and q.get("evidence_id")]
    for query in checked:
        line = f"- {query['evidence_id']}: {query['tool']}"
        if query.get("headline_check"):
            headline = query["headline_check"]
            line += f"; overall anomaly flag = {headline.get('anomaly_exists')}"
        lines.append(line)
    if not checked:
        lines.append("- No successful evidence query yet.")
    errors = [q for q in state["queries"] if not q.get("ok")]
    if errors:
        lines += ["", "## Tool errors", "", *[f"- {q.get('evidence_id', 'tool')}: {q.get('error', 'failed')}" for q in errors]]
    if state["hypotheses"]:
        lines += ["", "## Draft hypotheses (unverified)", "", *[
            f"- {item['hypothesis']} → {item.get('verdict') or 'undecided'} (draft {item['draft']})"
            for item in state["hypotheses"]]]
    review_issues = [issue for review in state["reviews"] for issue in review.get("issues", [])]
    open_issues = list(dict.fromkeys([*state["issues"], *review_issues]))
    lines += ["", "## Open issues", ""]
    lines += [f"- {issue}" for issue in open_issues] or ["- The saved evidence is insufficient for a checked final answer."]
    missing = list(dict.fromkeys(name for review in state["reviews"]
                                 for name in review.get("required_queries", [])))
    if missing:
        lines += ["", "## Suggested follow-up queries", "", *[f"- {name}" for name in missing]]
    lines += ["", "Inspect queries.json and state.json, then decide whether to investigate further or abstain.", ""]
    return "\n".join(lines)


def append_history(path: Path, *, case_id: str, snapshot_id: str, target: dict,
                   prediction: dict, trace: list[dict]) -> None:
    """Keep a compact, untrusted audit log; never feed its conclusions to an agent."""
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"case_id": case_id, "snapshot_id": snapshot_id, "metric": target.get("metric"),
             "country": target.get("country"), "anomaly_exists": prediction.get("anomaly_exists"),
             "root_cause_type": prediction.get("root_cause_type"),
             "evidence_ids": [q["evidence_id"] for q in trace if q.get("ok") and q.get("evidence_id")],
             "trusted_for_retrieval": False}
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
